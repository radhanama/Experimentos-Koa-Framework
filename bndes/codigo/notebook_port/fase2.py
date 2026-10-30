"""Phase-2 orchestrator (protocol: ~/projects/koa-bndes/PROTOCOLO_fase2.md).

    python3 -m koa.notebook_port.fase2 run --model gemini-2.5-flash --configs default --set tuning10 --reps 1,2,3
    python3 -m koa.notebook_port.fase2 run --model gemma4:e4b --configs base,chunk6k --set tuning10
    python3 -m koa.notebook_port.fase2 run --model X --configs chunk12k+indep --set validation10   # '+' combines

Run names: nb3__<model>__<config>__<set>__r<k>  (nb5/nb6: nbN__<model>__<config>__r<k>). Existing runs are
resumed (only failed items are redone), so a job can simply be relaunched after an interruption.
"""
from __future__ import annotations

import argparse
import fcntl
import sys

from koa.notebook_port import cli

LOCAL_MODELS = {"gemma4:e4b", "gemma3:4b", "llama3.2:3b", "qwen2.5:3b-instruct-q8_0", "qwen2.5:0.5b"}

# Each config: mods (prompt modifiers), thinking, temperature, max_output (None = keep default)
API_CONFIGS = {
    "default": {"mods": [], "thinking": "minimal"},                 # notebook verbatim (2.0-like: no thinking)
    "chunk12k": {"mods": ["chunk_chars=12000", "max_parts=1"]},
    "extrim15k": {"mods": ["example=trim:15000"]},
    "indep": {"mods": ["independent_items"]},
    "think": {"thinking": "low"},                                   # gemma-4 API: = model default (thinking on)
    "temp02": {"temperature": 0.2},
    # exploratory (post-hoc, 28/10; never selectable): compact example / TBox reduced to the allowed_* lists
    "excompact": {"mods": ["example=compact"]},
    "tboxcut": {"mods": ["candidate_list=only"]},
}
LOCAL_BASE = ["chunk_chars=8000", "example=trim:6000", "max_parts=1"]
LOCAL_CONFIGS = {
    "base": {"mods": LOCAL_BASE, "thinking": "minimal"},           # smallest change that fits 16k context
    "chunk6k": {"mods": ["chunk_chars=6000"]},
    "exdrop": {"mods": ["example=drop"]},
    "indep": {"mods": ["independent_items"]},
    "temp02": {"temperature": 0.2},
    "think": {"thinking": "low"},                                   # only gemma4:e4b supports think
    "excompact": {"mods": ["example=compact"]},                    # exploratory (post-hoc, 28/10)
    "tboxcut": {"mods": ["candidate_list=only"]},                  # exploratory (post-hoc, 28/10)
}
# phase 3 (prompt tuning, 30/10): g<N> = extraction guidance version vN; contsrc = continuation with the source
for _t in (API_CONFIGS, LOCAL_CONFIGS):
    _t.update({f"g{n}": {"mods": [f"guide=v{n}"]} for n in range(1, 10)})
    _t["contsrc"] = {"mods": ["cont=source"]}
NB5_CONFIGS = {"default": {"mods": [], "thinking": "minimal", "max_output": 0}}
NB6_CONFIGS = {"default": {"mods": [], "thinking": "minimal", "max_output": 0}}


def slug(model: str) -> str:
    return model.replace(":", "-").replace("/", "-").replace(".", "")


def small_context(model: str) -> bool:
    """Models whose context/quota cannot take the verbatim nb3 prompt (~40k tokens): local (16k on the GPU)
    and Gemma 4 via API (free tier, 16k input tokens/minute). They use the LOCAL_CONFIGS table (base = chunked)."""
    return model in LOCAL_MODELS or model.startswith("gemma-4")


def resolve(model: str, config: str, step: str) -> dict:
    local = small_context(model)
    table = {"nb3": LOCAL_CONFIGS if local else API_CONFIGS, "nb5": NB5_CONFIGS, "nb6": NB6_CONFIGS}[step]
    base = dict(table["base" if (local and step == "nb3") else "default"])
    out = {"mods": list(base.get("mods", [])), "thinking": base.get("thinking", "minimal"),
           "temperature": base.get("temperature"), "max_output": base.get("max_output")}
    for part in config.split("+"):
        if part in ("default", "base"):
            continue
        c = table[part]
        for m in c.get("mods", []):
            key = m.split("=")[0]
            out["mods"] = [x for x in out["mods"] if x.split("=")[0] != key] + [m]
        for k in ("thinking", "temperature", "max_output"):
            if k in c:
                out[k] = c[k]
    return out


def run_one(step: str, model: str, config: str, set_name: str | None, rep: int) -> int:
    local = model in LOCAL_MODELS
    r = resolve(model, config, step)
    name = f"{step}__{slug(model)}__{config}" + (f"__{set_name}" if set_name else "") + f"__r{rep}"
    args = ["run", "--step", step, "--name", name, "--provider", "ollama" if local else "gemini",
            "--model", model, "--thinking", r["thinking"], "--mods", ",".join(r["mods"]) or "notebook"]
    if (cli.RESULTS / name / "run.json").exists():
        args.append("--resume")
    if set_name:
        args += ["--contracts", set_name]
    if r["temperature"] is not None:
        args += ["--temperature", str(r["temperature"])]
    if local:
        mo = r["max_output"]
        mo = 6144 if mo is None else (8192 if mo == 0 else mo)   # nb5/nb6 local: 8192 (protocol §6), never unlimited
        args += ["--num-ctx", "16384,12288,8192", "--max-output-tokens", str(mo)]
    elif r["max_output"] is not None:
        args += ["--max-output-tokens", str(r["max_output"])]
    # one process per run: parallel jobs (e.g. reruns of failed items) skip a run another job holds
    cli.RESULTS.mkdir(parents=True, exist_ok=True)
    lock = open(cli.RESULTS / f".{name}.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"--- {name}: held by another job, skipped", flush=True)
        lock.close()
        return 0
    print(f"=== {name}: {' '.join(args)}", flush=True)
    try:
        return cli.main(args)
    except SystemExit as exc:   # e.g. model does not fit the GPU -> skipped, recorded in the log
        print(f"!!! {name}: {exc}", flush=True)
        return 1
    finally:
        lock.close()


def vars_from(model: str, k: int = 3, exclude: tuple = ("think",)) -> list[str]:
    """Reduced grid (PROTOCOLO §10, 26/10): the single variations that helped `model` most on the tuning set by the
    primary metric — those above the base mean, best first, up to k; if fewer than 2 helped, the 2 best anyway.
    `think` is excluded (only gemma4:e4b can think)."""
    from koa.notebook_port import analise_fase2 as A
    sel = A.select(A.collect(), slug(model))
    base = next(c for c in sel["candidates"] if c["config"] == sel["base"])
    singles = [c for c in sel["candidates"] if c["config"] != sel["base"] and "+" not in c["config"]
               and c["config"] not in exclude]
    singles.sort(key=lambda c: -c["primary"])
    helped = [c for c in singles if c["primary"] > base["primary"]][:k]
    chosen = helped if len(helped) >= 2 else singles[:2]
    return [c["config"] for c in chosen]


def finish(model: str, only_winner: bool = False, refine: bool = True, metric: str = "primary") -> int:
    """After noise + screening on the tuning set: refine (combo of the 2 best variants above the default, if any),
    re-select with the pre-registered rule, then run winner and runner-up on the validation set."""
    from koa.notebook_port import analise_fase2 as A
    sl = slug(model)
    sel = A.select(A.collect(), sl, metric)
    combo = sel.get("refine_combo") if refine else None
    if combo and not (cli.RESULTS / f"nb3__{sl}__{combo}__tuning10__r1" / "run.json").exists():
        run_one("nb3", model, combo, "tuning10", 1)
        sel = A.select(A.collect(), sl, metric)
    print(f"### [{metric}] {model}: winner={sel.get('winner')} runner_up={sel.get('runner_up')} inertia={sel.get('inertia')} "
          f"noise={sel.get('noise')}", flush=True)
    base = sel.get("base", "default")
    for cfg in [sel.get("winner")] + ([] if only_winner else [sel.get("runner_up")]):
        if cfg and cfg != base and not (cli.RESULTS / f"nb3__{sl}__{cfg}__validation10__r1" / "run.json").exists():
            run_one("nb3", model, cfg, "validation10", 1)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--step", default="nb3", choices=["nb3", "nb5", "nb6"])
    r.add_argument("--model", required=True)
    r.add_argument("--configs", default="default")
    r.add_argument("--set", default="tuning10")
    r.add_argument("--reps", default="1")
    f = sub.add_parser("finish")
    f.add_argument("--model", required=True)
    f.add_argument("--only-winner", action="store_true")
    f.add_argument("--no-refine", action="store_true")
    f.add_argument("--metric", default="primary", choices=["primary", "primary_v2"])
    v = sub.add_parser("vars-from")
    v.add_argument("--model", required=True)
    w = sub.add_parser("winner")
    w.add_argument("--model", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "finish":
        return finish(a.model, only_winner=a.only_winner, refine=not a.no_refine, metric=a.metric)
    if a.cmd == "vars-from":
        print(",".join(vars_from(a.model)))
        return 0
    if a.cmd == "winner":
        from koa.notebook_port import analise_fase2 as A
        print(A.select(A.collect(), slug(a.model)).get("winner") or "base")
        return 0
    for cfg in a.configs.split(","):
        for rep in a.reps.split(","):
            run_one(a.step, a.model, cfg, a.set if a.step == "nb3" else None, int(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
