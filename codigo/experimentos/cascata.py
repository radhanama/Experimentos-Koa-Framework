"""Cascata (FrugalGPT) sem chamada nova: o modelo base extrai tudo; as obras em que ele
devolveu ≤ k conceitos «sobem» para o modelo forte (usa-se a célula do forte nas
mesmas obras). Grava uma célula combinada por k, com a fração de obras que subiu.

Uso: python3 scripts/experimentos/cascata.py dados.json --base M1 --forte M2 --vocab emb30 \
        --uids uids.json --saida cascata.json
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--base", required=True)
    ap.add_argument("--forte", required=True)
    ap.add_argument("--vocab", default="emb30")
    ap.add_argument("--uids", required=True, help="JSON [uid] da amostra")
    ap.add_argument("--ks", default="0,1,2")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    d = json.load(open(a.arquivo))
    cs = [c for c in (d.get("celulas") or d.get("resultados")) if c.get("vocab") == a.vocab]
    base = next(c for c in cs if c["modelo"] == a.base)
    forte = next(c for c in cs if c["modelo"] == a.forte)
    uids = json.load(open(a.uids))

    def por(c):
        m = defaultdict(list)
        for p in c["_pares"]:
            m[p.split("|")[0]].append(p)
        return m

    pb, pf = por(base), por(forte)
    saida = []
    for k in [int(x) for x in a.ks.split(",")]:
        sobe = [u for u in uids if len(pb.get(u, [])) <= k]
        pares = [p for u in uids for p in (pf.get(u, []) if u in sobe else pb.get(u, []))]
        saida.append({"modelo": "cascata:%s→%s(≤%d)" % (a.base, a.forte, k), "vocab": a.vocab,
                      "texto": base.get("texto"), "prompt": "padrao", "sobe": len(sobe),
                      "fracao_sobe": round(len(sobe) / len(uids), 3), "_pares": sorted(pares),
                      "_tam": {u: 0 for u in uids}})
        print("k=%d: sobem %d de %d obras (%.0f%%)" % (k, len(sobe), len(uids), 100 * len(sobe) / len(uids)))
    json.dump({"celulas": saida}, open(a.saida, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
