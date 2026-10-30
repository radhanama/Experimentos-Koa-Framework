"""Phase 3 scoreboard: primary v2 (items F1 per contract, macro mean), P, R and grounding of nb3 runs, restricted to
the contracts of a set (default dev3), so phase-2 tuning runs and phase-3 runs compare on the same contracts.
An item that failed or did not parse counts as F1 0 (as in phase 2).
usage: python -m koa.notebook_port.placar_fase3 [--set dev3] RUN_DIR [RUN_DIR ...]   (paths or names under RESULTS)"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from koa.notebook_port import cli, evaluate as E

_B: set | None = None


def boiler() -> set:
    global _B
    if _B is None:
        _B = E.item_boilerplate([p.read_text(encoding="utf-8") for p in sorted(cli.SEM_REF.glob("*.pl"))])
    return _B


def score(run: Path, stems: list[str]) -> dict:
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    example = cli.EXAMPLE.read_text(encoding="utf-8")
    rows = []
    for stem in stems:
        info = next(((k, v) for k, v in meta["items"].items() if k == cli.sem_name(stem)), None)
        if info is None:
            continue
        k, v = info
        if v["status"] != "ok":
            rows.append({"f1": 0.0, "p": 0.0, "r": 0.0, "g": None})
            continue
        hyp = (run / "saida" / v["output"]).read_text(encoding="utf-8")
        ref = (cli.SEM_REF / k).read_text(encoding="utf-8")
        txt = (cli.CONTRACT_TXT / f"{stem}.txt").read_text(encoding="utf-8")
        ev = E.eval_abox_v2(hyp, ref, boiler(), txt, example)
        c = ev["clause_items_v2"]
        rows.append({"f1": c["f1"], "p": c["p"], "r": c["r"], "g": (ev.get("grounding") or {}).get("anchored"),
                     "n": c["n_hyp"]})
    n = len(rows)
    m = lambda key: round(sum(r[key] or 0 for r in rows) / n, 3) if n else None
    gs = [r["g"] for r in rows if r.get("g") is not None]
    return {"run": run.name, "n": n, "f1": m("f1"), "p": m("p"), "r": m("r"),
            "ground": round(sum(gs) / len(gs), 3) if gs else None,
            "items": sum(r.get("n", 0) for r in rows), "usd": meta.get("totals", {}).get("usd")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="dev3")
    ap.add_argument("runs", nargs="+")
    a = ap.parse_args(argv)
    stems = cli.CONTRACT_SETS[a.set]
    for r in a.runs:
        p = Path(r) if Path(r).exists() else cli.RESULTS / r
        s = score(p, stems)
        print(f"{s['run'][:62]:62} n={s['n']} F1={s['f1']:.2f} P={s['p']:.2f} R={s['r']:.2f} "
              f"ground={s['ground']} items={s['items']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
