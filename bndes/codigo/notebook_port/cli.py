"""Runner + evaluation CLI for the faithful notebook port (BNDES case).

    cd ~/projects/koa-bndes/framework
    python3 -m koa.notebook_port.cli smoke --provider gemini --model gemini-2.5-flash-lite
    python3 -m koa.notebook_port.cli run  --step nb3 --provider gemini --model reference --contracts eval6 --name nb3_ref_A
    python3 -m koa.notebook_port.cli eval --run nb3_ref_A                       # vs Antony's outputs
    python3 -m koa.notebook_port.cli eval --run nb3_ref_A --against nb3_ref_B   # run-to-run noise

``--model reference`` = the stand-in for the model Antony used in that notebook
(gemini-2.0-flash-lite → gemini-2.5-flash-lite; nb6: gemini-2.0-flash → gemini-2.5-flash).
Results go to ``$KOA_BNDES_RESULTS`` (default ~/projects/koa-bndes/resultados/<name>/).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path
from typing import Any

from koa.notebook_port import evaluate as E
from koa.notebook_port.llm import GpuFitError, LlmClient, OllamaClient, load_env_file, make_client
from koa.notebook_port.modifiers import PromptModifiers
from koa.notebook_port import pipeline as P
from koa.notebook_port.nb4_reconstructed import run_nb4r_contract

HOME = Path.home()
DATA = Path(os.environ.get("KOA_BNDES_DATA", HOME / "projects/koa-bndes/dados"))
RESULTS = Path(os.environ.get("KOA_BNDES_RESULTS", HOME / "projects/koa-bndes/resultados"))
ENV_FILE = os.environ.get("KOA_ENV_FILE", str(HOME / "projects/quempuc/.env"))

REF = DATA / "referencia"
CONTRACT_TXT = DATA / "contratos"
SEM_REF = REF / "contratos_SEM_UFO"
COM_REF = REF / "contratos_COM_UFO"
MODELS = REF / "modelos"
TBOX = MODELS / "KOA_ontology_bootstrap.pl"
# notebook 3 used KOA_048_2022_ETL.pl (61,752 chars) as its "Output Example"; that file is not in
# the material. Stand-in: Antony's own nb3 output for the same contract (SEM_UFO 048). Contract 048
# is therefore excluded from evaluation sets (its answer is in the prompt).
EXAMPLE = SEM_REF / "KOA_Contrato_OCS_048_2022_-_TGV_(ETL).pl"
UFO_BASE = MODELS / "UFO_Service_Contract_Ontology_v2.pl"
NEEDS_TXT = MODELS / "KOA_user_information_needs_gseg.txt"
REQ_PL = MODELS / "KOA_semantic_requirements_normalized.pl"
REQ_JSON = MODELS / "KOA_semantic_requirements_extracted.json"
GROUND_PL = MODELS / "KOA_semantic_ground.pl"

CONTRACT_SETS = {
    # 6 contracts with both references (SEM_UFO + COM_UFO), different years/sizes; not 048.
    "eval6": [
        "Contrato OCS 120_2020 - Art Stars",
        "Contrato OCS 050_2021 - IBM Connect Direct Ortec",
        "Contrato OCS 200_2020 - ESEC",
        "Contrato OCS 043_2021 - Rational",
        "Contrato OCS 011_2023 - Multiplus (BIG-IP)",
        "Contrato OCS 023_2024 - Soluti (e-CPF)",
    ],
}
# Phase 2 (PROTOCOLO_fase2.md): 46 eligible contracts (valid SEM_UFO reference; not 048, not the id
# collisions 027/2024 x2 and 159/2021 x2, not 134/2023), ordered by sha1("koa-fase2|"+stem); first 10 = tuning,
# next 10 = validation. Fixed before any phase-2 run.
CONTRACT_SETS["tuning10"] = [
    "Contrato OCS 023_2024 - Soluti (e-CPF)",
    "Contrato OCS 028_2022 - Telsinc",
    "Contrato OCS 050_2021 - IBM Connect Direct Ortec",
    "Contrato OCS 051_2024 - Certificados Wildcard e servidor específico (Certisign)",
    "Contrato OCS 112_2021 - Oi (Link Bloomberg DC principal)",
    "Contrato OCS 113_2021 - Algar (Link Bloomberg DC alternativo)",
    "Contrato OCS 118_2022 - Algar (0800)",
    "Contrato OCS 120_2020 - Art Stars",
    "Contrato OCS 150_2020 - BRQ RedHat",
    "Contrato OCS 225_2024 - Logicallis Plataforma de Dados",
]
CONTRACT_SETS["validation10"] = [
    "Contrato OCS 011_2022 - Zoom (Storage Huawei)",
    "Contrato OCS 011_2023 - Multiplus (BIG-IP)",
    "Contrato OCS 012_2022 - VS Data Storages de backup",
    "Contrato OCS 026_2024 - Certificados INFOCONV, eSocial e e-CNPJ (Soluti)",
    "Contrato OCS 046_2024 - SENSEDIA S",
    "Contrato OCS 065_2021 - SOFTON",
    "Contrato OCS 190_2020 - DB3 (links Internet)",
    "Contrato OCS 200_2020 - ESEC",
    "Contrato OCS 218_2023 - Lotus ICT",
    "Contrato OCS 259_2020 - Mundivox (links Internet)",
]
CONTRACT_SETS["pilot1"] = ["Contrato OCS 043_2021 - Rational"]   # timing pilot only (outside both sets)
CONTRACT_SETS["dev3"] = CONTRACT_SETS["tuning10"][:3]   # phase 3 prompt tuning (inside the tuning set)
CONTRACT_SETS["dev1"] = CONTRACT_SETS["tuning10"][:1]

# US$ per 1M tokens (input, output incl. thinking) — same table as the QuemPUC study (Anexo E, out/2026).
# Gemma via API and local Ollama: 0 (API Gemma price not verified; local = own hardware).
PRICES = {
    "gemini-2.5-flash-lite": (0.10, 0.40), "gemini-2.5-flash": (0.30, 2.50),
    "gemini-3.1-flash-lite": (0.25, 1.50), "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
}


def cost_usd(model: str, tin: int, tout: int, tthink: int) -> float:
    pin, pout = PRICES.get(model, (0.0, 0.0))
    return round((tin * pin + (tout + tthink) * pout) / 1e6, 6)
CONTRACT_SETS["eval2"] = CONTRACT_SETS["eval6"][:2]
CONTRACT_SETS["eval1"] = CONTRACT_SETS["eval6"][:1]

REFERENCE_MODEL = {"nb3": "gemini-2.0-flash-lite", "nb4": "gemini-2.0-flash-lite", "nb4r": "gemini-2.0-flash-lite",
                   "nb5": "gemini-2.0-flash-lite", "nb6": "gemini-2.0-flash"}


def sem_name(stem: str) -> str:
    return P.nb3_output_name(Path(stem + ".txt"))


def com_ref_for(sem_file: str) -> Path | None:
    for tr in COM_REF.glob("*_trace.json"):
        try:
            d = json.loads(tr.read_text(encoding="utf-8"))
        except Exception:
            continue
        if d.get("source_file") == sem_file:
            return tr.with_name(tr.name.replace("_trace.json", ".pl"))
    return None


def lost_calls(calls: list[dict]) -> int:
    """Errored calls whose prompt never got a later successful call within the same item."""
    lost = 0
    for i, c in enumerate(calls):
        if c.get("error") and not any(not d.get("error") and d.get("prompt_sha1") == c.get("prompt_sha1")
                                      for d in calls[i + 1:]):
            lost += 1
    return lost


_BOILER: set | None = None


def boilerplate() -> set:
    """Values present in >= 3 of Antony's 66 SEM_UFO files (cached per process)."""
    global _BOILER
    if _BOILER is None:
        _BOILER = E.boilerplate_values(p.read_text(encoding="utf-8") for p in sorted(SEM_REF.glob("*.pl")))
    return _BOILER


_IBOILER: set | None = None
_TXT_BY_ITEM: dict | None = None


def item_boilerplate() -> set:
    global _IBOILER
    if _IBOILER is None:
        _IBOILER = E.item_boilerplate(p.read_text(encoding="utf-8") for p in sorted(SEM_REF.glob("*.pl")))
    return _IBOILER


def contract_text_for(item: str) -> str:
    global _TXT_BY_ITEM
    if _TXT_BY_ITEM is None:
        _TXT_BY_ITEM = {sem_name(p.stem): p for p in CONTRACT_TXT.glob("*.txt")}
    p = _TXT_BY_ITEM.get(item)
    return p.read_text(encoding="utf-8") if p else ""


def git_head() -> str:
    try:
        root = Path(__file__).resolve().parents[2]
        h = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except Exception:
        return "?"


# ------------------------------------------------------------------------------- client


def build_client(args, step: str) -> LlmClient:
    model = args.model
    if model == "reference":
        model = REFERENCE_MODEL[step]
    if args.provider == "gemini":
        kw: dict[str, Any] = {}
        if args.temperature is not None:
            kw["temperature"] = args.temperature
        kw["thinking"] = None if args.thinking == "default" else args.thinking
        kw["max_output_tokens"] = None if args.max_output_tokens == 0 else args.max_output_tokens
        load_env_file(ENV_FILE)
        return make_client("gemini", model, **kw)
    if args.provider == "ollama":
        kw = {"num_predict": None if args.max_output_tokens == 0 else args.max_output_tokens}
        if args.temperature is not None:
            kw["temperature"] = args.temperature
        if args.thinking in ("minimal", "none"):
            kw["think"] = False
        elif args.thinking in ("low", "medium", "high"):
            kw["think"] = args.thinking
        last = None
        for ctx in [int(c) for c in str(args.num_ctx).split(",")]:
            client = make_client("ollama", model, num_ctx=ctx, **kw)
            try:
                info = client.ensure_gpu()
                print(f"[gpu] {model} num_ctx={ctx}: 100% VRAM ({info['size_vram']/2**30:.2f} GiB), "
                      f"{info.get('decode_tok_s')} tok/s", flush=True)
                return client
            except GpuFitError as exc:
                print(f"[gpu] {exc}", flush=True)
                last = exc
        raise SystemExit(f"{model}: does not fit 100% on GPU at any num_ctx in {args.num_ctx}; skipping ({last})")
    raise SystemExit(f"unknown provider {args.provider}")


# ------------------------------------------------------------------------------- run


def cmd_run(args) -> int:
    step = args.step
    mods = PromptModifiers.parse(args.mods)
    out = RESULTS / args.name
    if out.exists() and not args.resume:
        raise SystemExit(f"{out} exists (use --resume to skip finished items)")
    (out / "saida").mkdir(parents=True, exist_ok=True)
    client = build_client(args, step)
    client.raw_dir = out / "raw"
    meta_path = out / "run.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {
        "name": args.name, "step": step, "client": client.describe(), "requested_model": args.model,
        "modifiers": mods.as_dict(), "modifiers_label": mods.label(), "framework_commit": git_head(),
        "started": time.strftime("%Y-%m-%d %H:%M:%S"), "items": {}}
    calls_log = out / "calls.jsonl"

    def record(item: str, status: str, t0: float, n0: int, extra: dict | None = None) -> None:
        calls = client.calls[n0:]
        lost = lost_calls([c.summary() for c in calls])
        if status == "ok" and step in ("nb3", "nb4", "nb4r") and lost:
            # nb3's _call_gemini swallows a failed call (returns "") -> a lost part/chunk would be scored as a
            # partial success. An item with any lost call is an infrastructure failure: redone whole by --resume.
            status = "failed"
            extra = {**(extra or {}), "error": f"infra: {lost} chamada(s) perdida(s) (parte/pedaço sem resposta)"}
        with calls_log.open("a", encoding="utf-8") as fh:
            for c in calls:
                fh.write(json.dumps({"item": item, **c.summary()}, ensure_ascii=False) + "\n")
        meta["items"][item] = {
            "status": status, "seconds": round(time.time() - t0, 1), "calls": len(calls),
            "input_tokens": sum(c.input_tokens for c in calls), "output_tokens": sum(c.output_tokens for c in calls),
            "thinking_tokens": sum(c.thinking_tokens for c in calls),
            "llm_seconds": round(sum(c.latency_s for c in calls), 1),
            "usd": cost_usd(client.model, sum(c.input_tokens for c in calls), sum(c.output_tokens for c in calls),
                            sum(c.thinking_tokens for c in calls)),
            "truncated_prompt_calls": sum(1 for c in calls if "PROMPT_TRUNCATED" in (c.finish_reason or "")),
            "max_tokens_calls": sum(1 for c in calls if (c.finish_reason or "").startswith("MAX_TOKENS")),
            "finish_reasons": sorted({c.finish_reason for c in calls}), **(extra or {})}
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    if step in ("nb3", "nb4", "nb4r"):
        stems = CONTRACT_SETS.get(args.contracts) or [s.strip() for s in args.contracts.split(";") if s.strip()]
        bootstrap = TBOX.read_text(encoding="utf-8")
        example = EXAMPLE.read_text(encoding="utf-8")
        sem_dir = Path(args.input_sem) if args.input_sem else SEM_REF
        if args.input_sem and not sem_dir.is_absolute() and not sem_dir.exists():
            sem_dir = RESULTS / args.input_sem / "saida"
        for stem in stems:
            item = sem_name(stem)
            if meta["items"].get(item, {}).get("status") == "ok":
                continue
            client.tag = item[:60]
            t0, n0 = time.time(), len(client.calls)
            print(f"[{step}] {stem}", flush=True)
            try:
                if step == "nb3":
                    res = P.run_nb3_contract(client, CONTRACT_TXT / f"{stem}.txt", bootstrap, example, mods)
                    (out / "saida" / item).write_text(res["text"], encoding="utf-8")
                    record(item, "ok", t0, n0, {"output": item, "chunks": res["chunks"]})
                else:
                    runner = P.run_nb4_contract if step == "nb4" else run_nb4r_contract
                    res = runner(client, sem_dir / item, UFO_BASE, mods)
                    (out / "saida" / res["output_name"]).write_text(res["text"], encoding="utf-8")
                    if "trace" in res:
                        (out / "saida" / res["output_name"].replace(".pl", "_trace.json")).write_text(
                            json.dumps(res["trace"], ensure_ascii=False, indent=1), encoding="utf-8")
                    record(item, "ok", t0, n0, {"output": res["output_name"], "input_sem": str(sem_dir / item)})
            except Exception as exc:
                traceback.print_exc()
                record(item, "failed", t0, n0, {"error": f"{type(exc).__name__}: {str(exc)[:300]}"})
    elif step == "nb5":
        t0, n0 = time.time(), 0
        client.tag = "nb5"
        try:
            res = P.run_nb5(client, Path(args.input or NEEDS_TXT), out / "saida", mods)
            record("nb5", "ok", t0, n0, res)
        except Exception as exc:
            traceback.print_exc()
            record("nb5", "failed", t0, n0, {"error": f"{type(exc).__name__}: {str(exc)[:300]}"})
    elif step == "nb6":
        t0, n0 = time.time(), 0
        client.tag = "nb6"
        req = Path(args.input) if args.input else REQ_PL
        if args.input and not req.exists():
            req = RESULTS / args.input / "saida" / "KOA_semantic_requirements_normalized.pl"
        try:
            res = P.run_nb6(client, req, out / "saida", mods=mods)
            record("nb6", "ok", t0, n0, {**res, "requirements": str(req)})
        except Exception as exc:
            traceback.print_exc()
            record("nb6", "failed", t0, n0, {"error": f"{type(exc).__name__}: {str(exc)[:300]}", "requirements": str(req)})
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    items = meta["items"].values()
    meta["totals"] = {k: sum(i.get(k, 0) for i in items) for k in
                      ("calls", "input_tokens", "output_tokens", "thinking_tokens", "llm_seconds", "seconds", "usd")}
    meta["totals"]["ok"] = sum(1 for i in items if i["status"] == "ok")
    meta["totals"]["failed"] = sum(1 for i in items if i["status"] != "ok")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    if isinstance(client, OllamaClient) and not args.keep_loaded:
        client.unload()
    print(json.dumps(meta["totals"], indent=1))
    return 0


# ------------------------------------------------------------------------------- eval

KEY_METRICS = {
    "nb3": ["parse.valid_ratio", "parse.errors", "tbox_predicates_share.hyp", "metadata_pairs.f1", "clauses.f1", "clause_text_jaccard",
            "clause_facts_typed.f1", "clause_facts_value.f1", "clause_facts_value_specific.p",
            "clause_facts_value_specific.r", "clause_facts_value_specific.f1", "metadata_pairs_specific.f1"],
    "nb4": ["parse.valid_ratio", "agents.f1", "clauses.f1", "relations_clause_moment_role.f1",
            "relations_clause_role.f1", "relations_moment_role.f1", "clauses_with_relations.f1",
            "actions_soft.f1", "llm_overlay_empty"],
    "nb4r": None,
    "nb5": ["concepts_soft.f1", "taxonomies_soft.f1", "taxonomy_levels_soft.f1", "question_frames_soft.f1"],
    "nb6": ["parse.valid_ratio", "question_frames_copied.f1", "requirement_tags.f1", "alias_strings.f1"],
}


def cmd_core(args) -> int:
    """nb3: agreement of a run with the strong-model core (facts in >= 2 of the given strong runs)."""
    run = RESULTS / args.run
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    strong = [RESULTS / r for r in args.core.split(",")]
    rows = {}
    for item, info in sorted(meta["items"].items()):
        texts = [(r / "saida" / item).read_text(encoding="utf-8") for r in strong if (r / "saida" / item).exists()]
        if info.get("status") != "ok" or len(texts) < 2:
            rows[item] = {"status": info.get("status") if info.get("status") != "ok" else "no_core"}
            continue
        core = E.strong_core(texts, boilerplate())
        rows[item] = E.eval_vs_core((run / "saida" / info["output"]).read_text(encoding="utf-8"), core, boilerplate())
    scored = [r for r in rows.values() if "status" not in r]
    summary = {"run": args.run, "core_runs": args.core, "items": len(rows), "scored": len(scored),
               "macro_mean": E.macro_mean(scored), "per_item": rows}
    (run / "eval_vs_core.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary["macro_mean"], indent=1))
    return 0


def cmd_eval(args) -> int:
    run = RESULTS / args.run
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    step = meta["step"]
    against = args.against or "reference"
    other = None if against == "reference" else RESULTS / against
    rows: dict[str, dict] = {}
    for item, info in sorted(meta["items"].items()):
        if info.get("status") != "ok":
            rows[item] = {"status": info.get("status"), "error": info.get("error")}
            continue
        try:
            if step == "nb3":
                hyp = (run / "saida" / info["output"]).read_text(encoding="utf-8")
                ref = ((other / "saida" / item) if other else (SEM_REF / item)).read_text(encoding="utf-8")
                rows[item] = E.eval_abox(hyp, ref, TBOX.read_text(encoding="utf-8"), boilerplate())
                rows[item].update(E.eval_abox_v2(hyp, ref, item_boilerplate(), contract_text_for(item),
                                                 EXAMPLE.read_text(encoding="utf-8")))
            elif step in ("nb4", "nb4r"):
                hyp = (run / "saida" / info["output"]).read_text(encoding="utf-8")
                if other:
                    oinfo = json.loads((other / "run.json").read_text())["items"][item]
                    refp = other / "saida" / oinfo["output"]
                else:
                    refp = com_ref_for(item)
                if refp is None or not refp.exists():
                    rows[item] = {"status": "no_reference"}
                    continue
                rows[item] = E.eval_ufo(hyp, refp.read_text(encoding="utf-8"))
            elif step == "nb5":
                hyp = E.load_json(run / "saida" / "KOA_semantic_requirements_extracted.json")
                ref = E.load_json((other / "saida" / "KOA_semantic_requirements_extracted.json") if other else REQ_JSON)
                rows[item] = E.eval_unpacking(hyp, ref, NEEDS_TXT.read_text(encoding="utf-8"))
            elif step == "nb6":
                hyp = (run / "saida" / "KOA_semantic_ground.pl").read_text(encoding="utf-8")
                ref = ((other / "saida" / "KOA_semantic_ground.pl") if other else GROUND_PL).read_text(encoding="utf-8")
                rows[item] = E.eval_ground(hyp, ref)
            rows[item]["cost"] = {k: info.get(k) for k in ("calls", "input_tokens", "output_tokens", "thinking_tokens",
                                                            "llm_seconds", "seconds", "usd", "max_tokens_calls",
                                                            "truncated_prompt_calls")}
        except Exception as exc:
            rows[item] = {"status": "eval_error", "error": f"{type(exc).__name__}: {exc}"}
    scored = [r for r in rows.values() if "status" not in r]
    summary = {"run": args.run, "against": against, "step": step, "client": meta.get("client"),
               "modifiers": meta.get("modifiers_label"), "items": len(rows), "scored": len(scored),
               "coverage": round(len(scored) / len(rows), 4) if rows else 0.0,
               "macro_mean": E.macro_mean(scored), "per_item": rows}
    tag = against.replace("/", "_")
    (run / f"eval_vs_{tag}.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    keys = KEY_METRICS[step] or KEY_METRICS["nb4"]
    lines = [f"# {args.run} vs {against} ({step}, {meta.get('client', {}).get('model')}, mods={meta.get('modifiers_label')})", "",
             "| item | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for item, r in rows.items():
        f = E.flatten(r)
        lines.append(f"| {item[:48]} | " + " | ".join(
            (f"{f[k]:.3f}" if k in f else ("—" if "status" not in r else r["status"])) for k in keys) + " |")
    mm = summary["macro_mean"]
    lines.append("| **mean** | " + " | ".join(f"**{mm[k]:.3f}**" if k in mm else "—" for k in keys) + " |")
    lines += ["", f"coverage (items with parseable output scored): {summary['coverage']:.2f}"]
    (run / f"eval_vs_{tag}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


# ------------------------------------------------------------------------------- smoke


def cmd_smoke(args) -> int:
    client = build_client(args, "nb4")
    call = client.generate('Responda apenas com o JSON {"ok": true}.')
    print(json.dumps({**client.describe(), **call.summary(), "text": call.text[:200]}, ensure_ascii=False, indent=1))
    if isinstance(client, OllamaClient) and not args.keep_loaded:
        client.unload()
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="koa.notebook_port.cli", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def model_opts(p):
        p.add_argument("--provider", choices=["gemini", "ollama"], default="gemini")
        p.add_argument("--model", default="reference", help="model id, or 'reference' (stand-in for Antony's model)")
        p.add_argument("--thinking", default="minimal", help="minimal|low|medium|high|<budget>|default")
        p.add_argument("--temperature", type=float, default=None, help="default: provider default (as in the notebooks)")
        p.add_argument("--max-output-tokens", type=int, default=8192, help="8192 = 2.0-flash(-lite) cap; 0 = model default")
        p.add_argument("--num-ctx", default="16384,12288,8192", help="ollama: tried in order until 100%% GPU")
        p.add_argument("--keep-loaded", action="store_true", help="ollama: do not unload the model at the end")

    r = sub.add_parser("run", help="run one notebook step")
    r.add_argument("--step", choices=["nb3", "nb4", "nb4r", "nb5", "nb6"], required=True,
                   help="nb4r = RECONSTRUCTED per-clause UFO-L projection (see nb4_reconstructed.py)")
    r.add_argument("--name", required=True, help="results sub-directory")
    r.add_argument("--contracts", default="eval6", help="set name (eval6/eval2/eval1) or ';'-separated txt stems")
    r.add_argument("--mods", default="notebook", help="prompt modifiers, e.g. 'chunk_chars=12000,short_ids'")
    r.add_argument("--input-sem", default=None, help="nb4: SEM_UFO dir or a run name (default: Antony's SEM_UFO)")
    r.add_argument("--input", default=None, help="nb5: needs .txt; nb6: requirements .pl or nb5 run name")
    r.add_argument("--resume", action="store_true")
    model_opts(r)
    e = sub.add_parser("eval", help="evaluate a run")
    e.add_argument("--run", required=True)
    e.add_argument("--against", default=None, help="another run name (default: Antony's reference)")
    c = sub.add_parser("core", help="nb3: agreement with the strong-model core")
    c.add_argument("--run", required=True)
    c.add_argument("--core", required=True, help="comma-separated strong run names (>= 2 of them must agree)")
    s = sub.add_parser("smoke", help="one tiny call to check a provider/model")
    model_opts(s)
    args = ap.parse_args(argv)
    return {"run": cmd_run, "eval": cmd_eval, "smoke": cmd_smoke, "core": cmd_core}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
