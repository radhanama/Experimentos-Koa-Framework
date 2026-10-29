"""Phase-2 analysis: evaluates every run, applies the pre-registered selection rule, writes tables.

    KOA_BNDES_RESULTS=.../resultados/fase2 python3 -m koa.notebook_port.analise_fase2 [--json out.json]

Rules (PROTOCOLO_fase2.md §3, §6):
  coverage(contract) = run ok AND valid_ratio >= 0.90 AND >= 1 contract_clause; uncovered -> primary F1 = 0
  primary = mean over contracts of clause_facts_value_specific.f1 (vs Antony's SEM_UFO)
  noise range = [min, max] of the primary over the default/base repetitions on the tuning set
  winner = among configs with coverage >= 0.90, max primary; ties (|diff| <= noise width) broken by the
           TBox-predicate share, then by output tokens; inertia: default stays unless winner > max(noise range)
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from koa.notebook_port import cli
from koa.notebook_port import evaluate as E

RUN_RE = re.compile(r"^(nb3|nb5|nb6)__(.+?)__(.+?)(?:__(tuning10|validation10))?__r(\d+)$")
STRONG = {"tuning10": ["nb3__gemini-25-flash__default__tuning10__r1", "nb3__gemini-35-flash__default__tuning10__r1",
                       "nb3__gemma-4-31b-it__base__tuning10__r1"],
          "validation10": ["nb3__gemini-25-flash__default__validation10__r1", "nb3__gemini-35-flash__default__validation10__r1",
                           "nb3__gemma-4-31b-it__base__validation10__r1"]}


def _quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def evaluate_run(run: Path, against: str | None = None) -> dict:
    tag = against or "reference"
    out = run / f"eval_vs_{tag}.json"
    if not out.exists() or out.stat().st_mtime < (run / "run.json").stat().st_mtime:
        _quiet(cli.main, ["eval", "--run", run.name] + (["--against", against] if against else []))
    return json.loads(out.read_text(encoding="utf-8"))


def core_eval(run: Path, set_name: str) -> dict | None:
    strong = [s for s in STRONG[set_name] if (cli.RESULTS / s / "run.json").exists()]
    if len(strong) < 3:
        return None
    out = run / "eval_vs_core.json"
    newest = max((cli.RESULTS / s / "run.json").stat().st_mtime for s in strong + [run.name])
    if not out.exists() or out.stat().st_mtime < newest:
        _quiet(cli.main, ["core", "--run", run.name, "--core", ",".join(strong)])
    return json.loads(out.read_text(encoding="utf-8"))


def nb3_row(run: Path, set_name: str) -> dict:
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    ev = evaluate_run(run)
    core = core_eval(run, set_name)
    stems = cli.CONTRACT_SETS[set_name]
    per = []
    for st in stems:
        item = cli.sem_name(st)
        info = meta["items"].get(item, {})
        r = ev["per_item"].get(item, {})
        f = E.flatten(r) if "status" not in r else {}
        covered = bool(f) and f.get("parse.valid_ratio", 0) >= 0.90 and f.get("counts.clauses.hyp", 0) >= 1
        c = (core or {}).get("per_item", {}).get(item, {})
        per.append({
            "item": item, "covered": covered, "ran": info.get("status") == "ok",
            "primary": f.get("clause_facts_value_specific.f1", 0.0) if covered else 0.0,
            "primary_v2": f.get("clause_items_v2.f1", 0.0) if covered else 0.0,
            "p_v2": f.get("clause_items_v2.p") if covered else None,
            "r_v2": f.get("clause_items_v2.r", 0.0) if covered else 0.0,
            "anchored": f.get("grounding.anchored") if covered else None,
            "copied": f.get("grounding.copied_from_example") if covered else None,
            "core": (E.flatten(c).get("core_facts_specific.f1", 0.0) if covered and "status" not in c else (0.0 if core else None)),
            "tbox": f.get("tbox_predicates_share.hyp") if covered else None,
            "meta_f1": f.get("metadata_pairs.f1", 0.0) if covered else 0.0,
            "facts": f.get("counts.clause_facts.hyp", 0.0) if covered else 0.0,
            "in_tok": info.get("input_tokens", 0), "out_tok": info.get("output_tokens", 0) + info.get("thinking_tokens", 0),
            "llm_s": info.get("llm_seconds", 0.0), "usd": info.get("usd", 0.0),
            "max_tokens_calls": info.get("max_tokens_calls", 0), "truncated": info.get("truncated_prompt_calls", 0),
        })
    done = [p for p in per if p["ran"] or meta["items"].get(p["item"])]

    def m(k):
        vals = [p[k] for p in per if p[k] is not None]
        return round(mean(vals), 4) if vals else None
    return {"run": run.name, "n": len(per), "finished": len(done) == len(per) and "finished" in meta,
            "coverage": round(sum(p["covered"] for p in per) / len(per), 4),
            "primary": m("primary"), "primary_v2": m("primary_v2"), "p_v2": m("p_v2"), "r_v2": m("r_v2"),
            "anchored": m("anchored"), "copied": m("copied"), "core": m("core"), "tbox": m("tbox"), "meta_f1": m("meta_f1"),
            "facts": m("facts"), "in_tok": m("in_tok"), "out_tok": m("out_tok"), "llm_s": m("llm_s"),
            "usd": m("usd"), "per_contract": per}


def collect() -> dict:
    groups: dict = defaultdict(list)
    for run in sorted(cli.RESULTS.iterdir()):
        mt = RUN_RE.match(run.name)
        if not mt or not (run / "run.json").exists():
            continue
        step, model, config, set_name, rep = mt.groups()
        if step == "nb3" and set_name not in STRONG:      # pilots etc.
            continue
        if step == "nb3":
            row = nb3_row(run, set_name)
        elif step == "nb5":
            row = nb5_row(run)
        else:
            row = nb6_row(run)
        row["rep"] = int(rep)
        groups[(step, model, config, set_name)].append(row)
    return groups


def nb5_row(run: Path) -> dict:
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    info = meta["items"].get("nb5", {})
    if info.get("status") != "ok":
        return {"run": run.name, "valid": False, "error": info.get("error", "")[:120], "usd": info.get("usd", 0.0)}
    f = E.flatten(evaluate_run(run)["per_item"]["nb5"])
    return {"run": run.name, "valid": True, "concepts_r": f.get("concepts_soft.r"), "frames_r": f.get("question_frames_soft.r"),
            "tax_r": f.get("taxonomies_soft.r"), "levels_r": f.get("taxonomy_levels_soft.r"),
            "n_concepts": f.get("counts.concepts.hyp"), "grounded": f.get("evidence_grounded_in_input.hyp"),
            "out_tok": info.get("output_tokens", 0) + info.get("thinking_tokens", 0), "llm_s": info.get("llm_seconds"),
            "usd": info.get("usd", 0.0)}


def nb6_row(run: Path) -> dict:
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    info = meta["items"].get("nb6", {})
    if info.get("status") != "ok":
        return {"run": run.name, "pass": False, "why": "failed: " + info.get("error", "")[:120], "usd": info.get("usd", 0.0)}
    ev = evaluate_run(run)["per_item"]["nb6"]
    h = ev["integrity"][0]
    checks = {"valid>=0.95": ev["parse"]["valid_ratio"] >= 0.95,
              "qf_1_criterion": (h["qf_with_exactly_one_criterion"] or 0) == 1.0 and h["question_frames"] > 0,
              "criteria_with_signature": (h["criteria_with_signature"] or 0) == 1.0,
              "signatures_anchored": (h["signatures_anchored"] or 0) == 1.0,
              "level_rules": h["dimension_levels"] == 0 or h["level_rules"] >= h["dimension_levels"]}
    return {"run": run.name, "pass": all(checks.values()), "why": ",".join(k for k, v in checks.items() if not v),
            "criteria": h["criteria"], "qf": h["question_frames"], "usd": info.get("usd", 0.0)}


def select(groups: dict, model: str, metric: str = "primary") -> dict:
    base = "base" if any(k[1] == model and k[2] == "base" for k in groups) else "default"
    noise = [r[metric] for r in groups.get(("nb3", model, base, "tuning10"), []) if r["finished"]]
    if not noise:
        return {"model": model, "status": "no noise runs yet"}
    lo, hi = min(noise), max(noise)
    width = hi - lo
    cands = []
    for (step, mdl, cfg, st), rows in groups.items():
        if step != "nb3" or mdl != model or st != "tuning10" or "excompact" in cfg:   # exploratory: not selectable
            continue
        rows = [r for r in rows if r["finished"]]
        if not rows:
            continue
        cands.append({"config": cfg, "reps": len(rows), "primary": round(mean(r[metric] for r in rows), 4),
                      "coverage": round(mean(r["coverage"] for r in rows), 4),
                      "tbox": round(mean(r["tbox"] or 0 for r in rows), 4),
                      "out_tok": round(mean(r["out_tok"] or 0 for r in rows), 1)})
    ok = [c for c in cands if c["coverage"] >= 0.90]
    best_p = max((c["primary"] for c in ok), default=None)

    def key(c):  # ties within the noise width -> tbox share, then fewer output tokens
        tied = best_p is not None and best_p - c["primary"] <= width
        return (tied, c["primary"] if not tied else 0, c["tbox"], -c["out_tok"])
    ranked = sorted(ok, key=key, reverse=True)
    winner = ranked[0] if ranked else None
    default = next((c for c in cands if c["config"] == base), None)
    if winner and winner["config"] != base and not winner["primary"] > hi:
        winner_eff = default if default and default["coverage"] >= 0.90 else winner
        inertia = True
    else:
        winner_eff, inertia = winner, False
    runner = next((c for c in ranked if winner_eff and c["config"] != winner_eff["config"]), None)
    dm = default["primary"] if default else None
    above = sorted([c for c in cands if c["config"] not in (base,) and "+" not in c["config"] and dm is not None
                    and c["primary"] > dm], key=lambda c: -c["primary"])
    combo = "+".join(sorted(c["config"] for c in above[:2])) if len(above) >= 2 else None
    return {"model": model, "base": base, "noise": [lo, hi], "candidates": sorted(cands, key=lambda c: -c["primary"]),
            "winner": winner_eff["config"] if winner_eff else None, "inertia": inertia,
            "best_raw": winner["config"] if winner else None, "runner_up": runner["config"] if runner else None,
            "refine_combo": combo}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    groups = collect()
    models = sorted({k[1] for k in groups if k[0] == "nb3"})
    sel = {m: select(groups, m) for m in models}
    sel_v2 = {m: select(groups, m, "primary_v2") for m in models}
    out = {"groups": {"|".join(str(x) for x in k): v for k, v in groups.items()}, "selection": sel,
           "selection_v2": sel_v2}
    path = Path(a.json) if a.json else cli.RESULTS / "analise_fase2.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for tag, ss in (("v1", sel), ("v2", sel_v2)):
        for m, s in ss.items():
            print(tag, m, "noise", s.get("noise"), "winner", s.get("winner"), "inertia", s.get("inertia"),
                  "runner", s.get("runner_up"), "combo", s.get("refine_combo"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
