"""Fidelity-vs-noise table: runs A and B against Antony's reference, and A against B.

    python3 -m koa.notebook_port.relatorio --step nb3 --a nb3_ref_A --b nb3_ref_B [--metrics m1,m2]

Reads (and creates if missing) ``eval_vs_reference.json`` of A and B and ``eval_vs_<B>.json`` of A.
Fidelity holds when |mean(A,B vs ref)| is close to what A vs B gives — read with the cross-contract
baseline in mind (``--baseline``: the reference compared with a *different* contract).
"""
from __future__ import annotations

import argparse
import json
import sys

from koa.notebook_port import cli
from koa.notebook_port import evaluate as E

DEFAULT = {
    "nb3": ["parse.valid_ratio", "tbox_predicates_share.hyp", "metadata_pairs.f1", "clauses.f1", "clause_text_jaccard",
            "clause_facts_typed.f1", "clause_facts_value.f1", "clause_facts_value_specific.f1",
            "metadata_pairs_specific.f1"],
    "nb4": ["relations_clause_moment_role.f1", "relations_clause_role.f1", "relations_moment_role.f1",
            "clauses_with_relations.f1", "actions_soft.f1", "counts.relations.hyp"],
    "nb4r": ["agents.f1", "relations_clause_moment_role.f1", "relations_clause_role.f1", "relations_moment_role.f1",
             "by_family_clause_role.duty.f1", "by_family_clause_role.right.f1", "by_family_clause_role.power.f1",
             "actions_soft.f1", "counts.relations.hyp"],
    "nb5": ["concepts_soft.f1", "taxonomies_soft.f1", "taxonomy_levels_soft.f1", "question_frames_soft.f1",
            "counts.concepts.hyp", "counts.question_frames.hyp", "evidence_grounded_in_input.hyp"],
    "nb6": ["parse.valid_ratio", "question_frames_copied.f1", "requirement_tags.f1", "alias_strings.f1",
            "integrity.hyp.criteria", "integrity.hyp.qf_with_exactly_one_criterion", "integrity.hyp.signatures_anchored"],
}


def _eval(run: str, against: str | None) -> dict:
    tag = (against or "reference").replace("/", "_")
    path = cli.RESULTS / run / f"eval_vs_{tag}.json"
    # always re-evaluate (cheap) so a run resumed after a previous eval is never read stale
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        cli.main(["eval", "--run", run] + (["--against", against] if against else []))
    return json.loads(path.read_text(encoding="utf-8"))


def table(step: str, a: str, b: str, metrics: list[str]) -> str:
    ea, eb, eab = _eval(a, None), _eval(b, None), _eval(a, b)
    items = sorted(ea["per_item"])
    out = [f"### {step}: {a} / {b}", "",
           "| contract | metric | A vs ref | B vs ref | A vs B (noise) |", "|---|---|---|---|---|"]

    def val(e, item, m):
        f = E.flatten(e["per_item"].get(item, {}))
        return f"{f[m]:.3f}" if m in f else "—"

    for m in metrics:
        for it in items:
            out.append(f"| {it.replace('KOA_', '')[:34]} | {m} | {val(ea, it, m)} | {val(eb, it, m)} | {val(eab, it, m)} |")
        mm = [e["macro_mean"].get(m) for e in (ea, eb, eab)]
        out.append(f"| **mean** | **{m}** | " + " | ".join(f"**{x:.3f}**" if x is not None else "—" for x in mm) + " |")
    return "\n".join(out) + "\n"


def summary(step: str, a: str, b: str, metrics: list[str]) -> str:
    ea, eb, eab = _eval(a, None), _eval(b, None), _eval(a, b)
    out = [f"| metric ({step}) | A vs ref | B vs ref | A vs B (noise) |", "|---|---|---|---|"]
    for m in metrics:
        mm = [e["macro_mean"].get(m) for e in (ea, eb, eab)]
        out.append(f"| {m} | " + " | ".join(f"{x:.3f}" if x is not None else "—" for x in mm) + " |")
    return "\n".join(out) + "\n"


def baseline(step: str, metrics: list[str]) -> str:
    """Floor: each eval6 reference vs the reference of the NEXT contract (cyclic) — what a model
    would score by producing a well-formed answer for the wrong contract (shared boilerplate)."""
    stems = cli.CONTRACT_SETS["eval6"]
    rows = []
    for i, st in enumerate(stems):
        nxt = stems[(i + 1) % len(stems)]
        a, b = cli.sem_name(st), cli.sem_name(nxt)
        if step == "nb3":
            rows.append(E.eval_abox((cli.SEM_REF / a).read_text(encoding="utf-8"), (cli.SEM_REF / b).read_text(encoding="utf-8"),
                                    cli.TBOX.read_text(encoding="utf-8"), cli.boilerplate()))
        else:
            ra, rb = cli.com_ref_for(a), cli.com_ref_for(b)
            rows.append(E.eval_ufo(ra.read_text(encoding="utf-8"), rb.read_text(encoding="utf-8")))
    mm = E.macro_mean(rows)
    return "| metric | reference vs other contract (floor) |\n|---|---|\n" + "\n".join(
        f"| {m} | {mm[m]:.3f} |" for m in metrics if m in mm) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", required=True)
    ap.add_argument("--a", default=None)
    ap.add_argument("--b", default=None)
    ap.add_argument("--metrics", default=None)
    ap.add_argument("--summary", action="store_true", help="means only")
    ap.add_argument("--baseline", action="store_true", help="cross-contract floor (nb3/nb4 references)")
    args = ap.parse_args(argv)
    metrics = args.metrics.split(",") if args.metrics else DEFAULT[args.step]
    if args.baseline:
        print(baseline(args.step, metrics))
        return 0
    print((summary if args.summary else table)(args.step, args.a, args.b, metrics))
    return 0


if __name__ == "__main__":
    sys.exit(main())
