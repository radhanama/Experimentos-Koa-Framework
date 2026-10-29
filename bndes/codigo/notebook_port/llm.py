"""LLM transport for the notebook port: Gemini REST API and Ollama, stdlib only.

Every call is recorded (tokens, latency, finish reason, prompt size) so the runner can report
cost and speed per contract. API keys are read from the environment at call time and are never
logged, written or echoed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_OLLAMA_URL = "http://localhost:11434"

# Antony's notebooks used gemini-2.0-flash-lite (nb 1,3,4,5) and gemini-2.0-flash (nb 6). Both
# were retired by Google; these are the closest successors. To keep the old behaviour we cap
# output at 8192 tokens (the 2.0 models' limit — notebook 3's continuation step depends on it)
# and switch thinking off (the 2.0 models had none). Temperature is left at the API default,
# as in the notebooks (none of nb 3–6 sets it).
STAND_INS = {
    "gemini-2.0-flash-lite": "gemini-2.5-flash-lite",
    "gemini-2.0-flash": "gemini-2.5-flash",
}


_EXHAUSTED: dict[str, set[int]] = {}
_PROBING: dict[str, bool] = {}


def _is_spending_cap(body: str) -> bool:
    """Billing stop (not a rate limit): 'monthly spending cap' or 'exceeded your current quota' without a per-minute /
    per-day quota id (those are rate limits: Gemma's 16k tokens/min, free-tier requests/day)."""
    b = body.lower()
    if "spending cap" in b:
        return True
    return "exceeded your current quota" in b and "perminute" not in b and "perday" not in b


def _spending_cap_pause(model: str, msg: str, probe_every_s: int = 600) -> None:
    """Hard stop for this model: log loudly, write an alert file, wait and re-probe until the API answers again.
    The pending call is then retried — nothing is recorded as a failure."""
    import sys
    alert_dir = Path(os.environ.get("KOA_BNDES_RESULTS", ".")) / "logs"
    alert_dir.mkdir(parents=True, exist_ok=True)
    alert = alert_dir / f"ALERTA_cota_{model}.txt"
    alert.write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} PAUSADO: {msg}\n", encoding="utf-8")
    print(f"\n!!!!! COTA/LIMITE DE GASTO atingido para {model}: fila PAUSADA (sonda a cada {probe_every_s} s). "
          f"Alerta: {alert}\n", file=sys.stderr, flush=True)
    while True:
        time.sleep(probe_every_s)
        _PROBING[model] = True
        try:
            GeminiClient(model=model, max_output_tokens=8, thinking=None, max_http_retries=1).generate("ok")
            with alert.open("a", encoding="utf-8") as fh:
                fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} RETOMADO\n")
            print(f"!!!!! {model}: API respondeu de novo, fila retomada", file=sys.stderr, flush=True)
            return
        except Exception as exc:   # still capped (the probe itself would pause recursively: guard below)
            with alert.open("a", encoding="utf-8") as fh:
                fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} ainda bloqueado: {str(exc)[:120]}\n")
        finally:
            _PROBING[model] = False
_TPM_HISTORY: dict[str, list] = {}


@dataclass
class LlmCall:
    provider: str
    model: str
    requested_model: str | None
    prompt_chars: int
    prompt_sha1: str
    text: str = ""
    finish_reason: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    latency_s: float = 0.0
    attempts: int = 1
    key_index: int | None = None   # which key of the pool answered (never the key itself)
    ts: float = 0.0                # unix time when the call started (to locate API outage windows)
    error: str | None = None
    tag: str = ""

    def summary(self) -> dict[str, Any]:
        d = asdict(self)
        d.pop("text")
        d["response_chars"] = len(self.text or "")
        return d


class LlmError(RuntimeError):
    pass


class GpuFitError(LlmError):
    """The Ollama model (at this num_ctx) is not 100% in VRAM — refuse to run on CPU."""


@dataclass
class LlmClient:
    """Base client. ``generate`` returns an :class:`LlmCall`; failures raise :class:`LlmError`."""

    provider: str = ""
    model: str = ""
    calls: list[LlmCall] = field(default_factory=list)
    raw_dir: Path | None = None   # when set, every response text is saved here
    tag: str = ""                 # free label copied into each call record (e.g. contract id)

    def generate(self, prompt: str, *, requested_model: str | None = None,
                 overrides: dict[str, Any] | None = None) -> LlmCall:
        call = LlmCall(provider=self.provider, model=self.model, requested_model=requested_model,
                       prompt_chars=len(prompt), prompt_sha1=hashlib.sha1(prompt.encode()).hexdigest()[:12],
                       tag=self.tag, ts=round(time.time(), 1))
        t0 = time.time()
        try:
            self._generate(prompt, call, overrides or {})
        except Exception as exc:
            call.error = f"{type(exc).__name__}: {str(exc)[:300]}"
            call.latency_s = round(time.time() - t0, 2)
            self.calls.append(call)
            raise
        call.latency_s = round(time.time() - t0, 2)
        self.calls.append(call)
        if self.raw_dir is not None:
            self.raw_dir.mkdir(parents=True, exist_ok=True)
            n = len(self.calls)
            (self.raw_dir / f"{n:04d}_{(self.tag or 'call')[:60]}.txt").write_text(call.text or "", encoding="utf-8")
        return call

    def _generate(self, prompt: str, call: LlmCall, overrides: dict[str, Any]) -> None:  # pragma: no cover
        raise NotImplementedError

    def describe(self) -> dict[str, Any]:
        return {"provider": self.provider, "model": self.model}


def _post_json(url: str, body: dict, headers: dict[str, str], timeout: float) -> dict:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


@dataclass
class GeminiClient(LlmClient):
    provider: str = "gemini"
    temperature: float | None = None          # None = API default (as in the notebooks)
    max_output_tokens: int | None = 8192      # 2.0-flash(-lite) limit; None = model default
    thinking: str | int | None = "minimal"    # minimal|low|medium|high|<budget int>|None(=model default)
    timeout_s: float = 600.0
    max_http_retries: int = 8   # 503 'high demand' spells can last minutes
    max_retry_seconds: float = 900.0  # give up a call after 15 min of 5xx/429 (infra outage; item -> --resume later)
    api_key_env: str = "GEMINI_API_KEY"
    # Gemma 4 via API is free-tier only: 16 000 input tokens / minute / model. Pace calls proactively
    # (estimated tokens = chars / 3.2) instead of burning 429 retries. None = no pacing.
    tpm_limit: int | None = None

    def _thinking_config(self) -> dict | None:
        t = self.thinking
        if t is None or t == "default":
            return None
        m = self.model
        if m.startswith("gemini-2.5"):
            budgets = {"minimal": 0, "none": 0, "low": 1024, "medium": 8192, "high": 24576}
            budget = int(t) if str(t).lstrip("-").isdigit() else budgets[str(t)]
            if "pro" in m and budget == 0:
                budget = 128   # 2.5-pro cannot switch thinking off
            return {"thinkingBudget": budget}
        if m.startswith("gemini-3"):
            level = {"none": "minimal"}.get(str(t), str(t))
            return {"thinkingLevel": level}
        if m.startswith("gemma-4"):
            # API Gemma 4 accepts only thinkingLevel=minimal (= thinking off); any other level/budget is a
            # 400. Without thinkingConfig it thinks by default — so "low"/"high" mean "model default (on)".
            return {"thinkingLevel": "minimal"} if str(t) in ("minimal", "none", "0") else None
        return None  # other models: leave model default

    @staticmethod
    def key_pool(api_key_env: str = "GEMINI_API_KEY") -> list[str]:
        """GEMINI_API_KEY first, then the GEMINI_API_KEYS pool (same convention as quempuc's
        app/utils/gemini_model.py, which rotates keys when a free-tier daily quota runs out)."""
        keys = [os.environ.get(api_key_env) or os.environ.get("GOOGLE_API_KEY") or ""]
        keys += re.split(r"[,;\s]+", os.environ.get("GEMINI_API_KEYS", ""))
        out = []
        for k in keys:
            k = k.strip().strip('"').strip("'")
            if k and k not in out:
                out.append(k)
        return out

    def _pace(self, prompt: str) -> None:
        limit = self.tpm_limit if self.tpm_limit is not None else (15000 if self.model.startswith("gemma-4") else None)
        if not limit:
            return
        est = len(prompt) / 3.2
        hist = _TPM_HISTORY.setdefault(self.model, [])
        while True:
            now = time.time()
            hist[:] = [(t, n) for t, n in hist if now - t < 61]
            if sum(n for _, n in hist) + est <= limit or not hist:
                break
            time.sleep(max(1.0, 61 - (now - hist[0][0])))
        hist.append((time.time(), est))

    def _generate(self, prompt: str, call: LlmCall, overrides: dict[str, Any]) -> None:
        self._pace(prompt)
        pool = self.key_pool(self.api_key_env)
        if not pool:
            raise LlmError(f"{self.api_key_env} not set in the environment")
        cfg: dict[str, Any] = {}
        temperature = overrides.get("temperature", self.temperature)
        if temperature is not None:
            cfg["temperature"] = temperature
        max_out = overrides.get("max_output_tokens", self.max_output_tokens)
        if max_out:
            cfg["maxOutputTokens"] = int(max_out)
        th = self._thinking_config()
        if th is not None:
            cfg["thinkingConfig"] = th
        body: dict[str, Any] = {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
        if cfg:
            body["generationConfig"] = cfg
        url = GEMINI_URL.format(model=self.model)
        last = None
        dead = _EXHAUSTED.setdefault(self.model, set())
        attempt = 0
        t_start = time.time()
        while attempt < self.max_http_retries:
            attempt += 1
            call.attempts = attempt
            live = [i for i in range(len(pool)) if i not in dead]
            if not live:
                raise LlmError(f"all {len(pool)} keys exhausted their daily quota for {self.model}")
            call.key_index = live[0]
            try:
                payload = _post_json(url, body, {"x-goog-api-key": pool[live[0]]}, self.timeout_s)
                break
            except urllib.error.HTTPError as exc:
                full = exc.read().decode("utf-8", "replace")
                msg = full[:300]
                last = LlmError(f"HTTP {exc.code}: {msg}")
                if exc.code == 429 and _is_spending_cap(full):
                    if _PROBING.get(self.model):
                        raise LlmError(f"spending cap: {msg}") from None
                    _spending_cap_pause(self.model, msg)   # blocks until the project can spend again
                    attempt -= 1
                    continue
                if exc.code == 429 and "PerDay" in full:
                    dead.add(live[0])          # daily quota gone for this key+model: next key, no sleep
                    attempt -= 1
                    continue
                if exc.code in (429, 500, 502, 503, 504) and attempt < self.max_http_retries \
                        and time.time() - t_start < self.max_retry_seconds:
                    time.sleep(min(60, 15 * attempt))
                    continue
                raise last from None
            except (urllib.error.URLError, TimeoutError) as exc:
                last = LlmError(f"network: {exc}")
                if attempt < self.max_http_retries:
                    time.sleep(min(60, 15 * attempt))
                    continue
                raise last from None
        else:
            raise last or LlmError("unknown")
        cands = payload.get("candidates") or []
        parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
        call.text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        call.finish_reason = (cands[0].get("finishReason") if cands else None) or \
            ((payload.get("promptFeedback") or {}).get("blockReason") or "NO_CANDIDATE")
        u = payload.get("usageMetadata") or {}
        call.input_tokens = int(u.get("promptTokenCount") or 0)
        call.output_tokens = int(u.get("candidatesTokenCount") or 0)
        call.thinking_tokens = int(u.get("thoughtsTokenCount") or 0)

    def describe(self) -> dict[str, Any]:
        return {"provider": "gemini", "model": self.model, "temperature": self.temperature,
                "max_output_tokens": self.max_output_tokens, "thinking": self.thinking}


@dataclass
class OllamaClient(LlmClient):
    """Ollama chat client that refuses to run anywhere but 100% on the GPU.

    ``ensure_gpu()`` loads the model with the intended ``num_ctx`` and checks ``/api/ps``
    (``size_vram == size``). Every call also passes ``num_gpu`` (layers to offload) so that a
    model that does not fit fails instead of spilling to the CPU.
    """

    provider: str = "ollama"
    base_url: str = field(default_factory=lambda: os.environ.get("OLLAMA_URL", DEFAULT_OLLAMA_URL))
    num_ctx: int = 16384
    num_gpu: int = 99
    temperature: float | None = None
    num_predict: int | None = 8192
    think: bool | str | None = None     # None = model default; False = off; "low"/"medium"/"high"
    timeout_s: float = 900.0
    keep_alive: str = "10m"
    min_tokens_per_s: float = 8.0   # 2nd guard: a CPU spill shows up as a few tok/s
    gpu_checked: bool = False

    def _options(self, overrides: dict[str, Any]) -> dict[str, Any]:
        opts: dict[str, Any] = {"num_ctx": self.num_ctx, "num_gpu": self.num_gpu}
        temperature = overrides.get("temperature", self.temperature)
        if temperature is not None:
            opts["temperature"] = temperature
        npred = overrides.get("max_output_tokens", self.num_predict)
        if npred:
            opts["num_predict"] = int(npred)
        return opts

    def ps(self) -> list[dict]:
        with urllib.request.urlopen(self.base_url + "/api/ps", timeout=30) as r:
            return json.loads(r.read().decode()).get("models", [])

    def unload(self) -> None:
        try:
            _post_json(self.base_url + "/api/generate", {"model": self.model, "keep_alive": 0}, {}, 60)
        except Exception:
            pass

    def ensure_gpu(self) -> dict:
        """Load the model at ``num_ctx`` and verify it is entirely in VRAM. Raises GpuFitError."""
        body = {"model": self.model, "prompt": "ok", "stream": False, "keep_alive": self.keep_alive,
                "options": {"num_ctx": self.num_ctx, "num_gpu": self.num_gpu, "num_predict": 1}}
        try:
            _post_json(self.base_url + "/api/generate", body, {}, 600)
        except urllib.error.HTTPError as exc:
            raise GpuFitError(f"load failed at num_ctx={self.num_ctx}: HTTP {exc.code} "
                              f"{exc.read().decode('utf-8', 'replace')[:200]}") from None
        for m in self.ps():
            if m.get("name") == self.model or m.get("model") == self.model:
                size, vram = int(m.get("size") or 0), int(m.get("size_vram") or 0)
                info = {"model": self.model, "num_ctx": self.num_ctx, "size": size, "size_vram": vram,
                        "context_length": m.get("context_length")}
                if size and vram == size:
                    # /api/ps under-reports ``size`` for some runners (llama.cpp: gemma4:e4b shows
                    # 0.43 GB for a ~5 GB model), so also require GPU-like decoding speed.
                    probe = {"model": self.model, "prompt": "Conte de 1 a 40 por extenso.", "stream": False,
                             "keep_alive": self.keep_alive, "think": False,
                             "options": {"num_ctx": self.num_ctx, "num_gpu": self.num_gpu, "num_predict": 48}}
                    try:
                        d = _post_json(self.base_url + "/api/generate", probe, {}, 600)
                    except urllib.error.HTTPError:
                        probe.pop("think")
                        d = _post_json(self.base_url + "/api/generate", probe, {}, 600)
                    tps = d.get("eval_count", 0) / max(d.get("eval_duration", 1) / 1e9, 1e-9)
                    info["decode_tok_s"] = round(tps, 1)
                    if d.get("eval_count", 0) >= 8 and tps < self.min_tokens_per_s:
                        self.unload()
                        raise GpuFitError(f"{self.model} at num_ctx={self.num_ctx} decodes at {tps:.1f} tok/s "
                                          f"(< {self.min_tokens_per_s}); probably running on CPU")
                    self.gpu_checked = True
                    return info
                self.unload()
                raise GpuFitError(f"{self.model} at num_ctx={self.num_ctx} is only {vram}/{size} bytes in VRAM")
        raise GpuFitError(f"{self.model} not listed in /api/ps after load")

    def _generate(self, prompt: str, call: LlmCall, overrides: dict[str, Any]) -> None:
        if not self.gpu_checked:
            self.ensure_gpu()
        body: dict[str, Any] = {"model": self.model, "stream": False, "keep_alive": self.keep_alive,
                                "messages": [{"role": "user", "content": prompt}],
                                "options": self._options(overrides)}
        if self.think is not None:
            body["think"] = self.think
        try:
            payload = _post_json(self.base_url + "/api/chat", body, {}, self.timeout_s)
        except urllib.error.HTTPError as exc:
            raise LlmError(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}") from None
        msg = payload.get("message") or {}
        call.text = msg.get("content", "") or ""
        done = payload.get("done_reason") or ""
        call.finish_reason = {"length": "MAX_TOKENS", "stop": "STOP"}.get(done, done.upper())
        call.input_tokens = int(payload.get("prompt_eval_count") or 0)
        call.output_tokens = int(payload.get("eval_count") or 0)
        if call.input_tokens >= self.num_ctx - 8:
            # Ollama silently truncates prompts longer than num_ctx; flag it in the record.
            call.finish_reason = (call.finish_reason + "|PROMPT_TRUNCATED_AT_NUM_CTX").strip("|")

    def describe(self) -> dict[str, Any]:
        return {"provider": "ollama", "model": self.model, "num_ctx": self.num_ctx, "num_gpu": self.num_gpu,
                "temperature": self.temperature, "num_predict": self.num_predict, "think": self.think}


def make_client(provider: str, model: str, **kw: Any) -> LlmClient:
    if provider == "gemini":
        return GeminiClient(model=STAND_INS.get(model, model), **kw)
    if provider == "ollama":
        return OllamaClient(model=model, **kw)
    raise ValueError(f"unknown provider {provider!r}")


def load_env_file(path: str | os.PathLike, names: tuple[str, ...] = ("GEMINI_API_KEY", "GEMINI_API_KEYS")) -> list[str]:
    """Copy selected variables from a dotenv file into ``os.environ`` (values never printed)."""
    loaded = []
    p = Path(path).expanduser()
    if not p.exists():
        return loaded
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        if k in names and not os.environ.get(k):
            os.environ[k] = v.strip().strip('"').strip("'")
            loaded.append(k)
    return loaded
