"""Posição dentro do lote: obras do fim do prompt saem piores? («lost in the middle»)

Sem chamada nova: reaproveita grade_contexto.json (mesmas 600 obras em lotes de 25,
100 e 300). A ordem das obras no prompt é a da amostra (uid ordenado por
professor), passada em `--ordem` (JSON [{professor, uids}]). Para cada célula,
divide as posições do lote em 5 faixas e mede cobertura e conceitos/obra; a mesma
obra no lote de 25 serve de controle (ali ela fica sempre perto do começo).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("grade")
    ap.add_argument("--ordem", required=True)
    ap.add_argument("--faixas", type=int, default=5)
    a = ap.parse_args()
    ordem = json.load(open(a.ordem))
    celulas = json.load(open(a.grade))["celulas"]
    # Obra em coautoria entre os professores da amostra vai em DOIS lotes, em
    # posições diferentes — o fato de uma posição apareceria na outra. Só as
    # exclusivas entram.
    vezes = defaultdict(int)
    for prof in ordem:
        for uid in prof["uids"]:
            vezes[uid] += 1
    print("obras: %d envios, %d distintas, %d exclusivas"
          % (sum(vezes.values()), len(vezes), sum(1 for v in vezes.values() if v == 1)))
    por_modelo = defaultdict(dict)
    for c in celulas:
        m = defaultdict(int)
        for p in c["_pares"]:
            m[p.split("|")[0]] += 1
        por_modelo[c["modelo"]][c["lote"]] = m
    for modelo, lotes in por_modelo.items():
        print("\n" + modelo)
        print("%5s  " % "lote" + "  ".join("faixa%d cob c/o (ctl)" % (i + 1) for i in range(a.faixas)))
        controle = lotes.get(min(lotes))
        for lote, m in sorted(lotes.items()):
            fx = defaultdict(lambda: [0, 0, 0, 0])      # n, cobertas, conceitos, cobertas no controle
            for prof in ordem:
                for i, uid in enumerate(prof["uids"]):
                    if vezes[uid] > 1:
                        continue
                    pos = i % lote
                    f = min(a.faixas - 1, pos * a.faixas // lote)
                    fx[f][0] += 1
                    fx[f][1] += m.get(uid, 0) > 0
                    fx[f][2] += m.get(uid, 0)
                    fx[f][3] += controle.get(uid, 0) > 0
            print("%5d  " % lote + "  ".join(
                "%.2f %.1f (%.2f)" % (v[1] / v[0], v[2] / v[0], v[3] / v[0]) for _, v in sorted(fx.items())))


if __name__ == "__main__":
    main()
