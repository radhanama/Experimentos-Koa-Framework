"""Compara saídas de busca_por_etapa.py de PROCESSOS diferentes (uma KB por processo).

A 1ª rodada do 1º arquivo é a referência; toda rodada de todos os arquivos é
comparada a ela (intent igual, jaccard de átomos e do top-3, zeros).
Uso: python3 scripts/experimentos/comparar_buscas.py prod.json kb_a.json kb_b.json
"""
from __future__ import annotations

import json
import sys

sys.path.insert(0, "/app/scripts/experimentos")
sys.path.insert(0, "scripts/experimentos")

from busca_por_etapa import comparar   # noqa: E402


def main() -> None:
    arquivos = sys.argv[1:]
    ref = json.load(open(arquivos[0]))["rodadas"][0]["respostas"]
    print("%-40s %-6s %5s %7s %7s %7s %6s" % ("kb / rodada", "zeros", "erros", "intent", "atoms", "top3", "seg"))
    for f in arquivos:
        d = json.load(open(f))
        for i, r in enumerate(d["rodadas"]):
            c = comparar(ref, r["respostas"])
            print("%-40s %-6d %5d %7.3f %7.3f %7.3f %6d" % (
                ("%s #%d" % (d.get("kb", f).split("/")[-1], i + 1))[:40], r["zeros"], r["erros"],
                c["intent_igual"], c["atoms_jaccard"], c["top3_jaccard"], r["segundos"]))


if __name__ == "__main__":
    main()
