# -*- coding: utf-8 -*-
"""Título, resumo e palavras-chave do autor das obras dos experimentos — para os
EXEMPLOS do artigo (casos bons e ruins, lado a lado por modelo).

Junta, para todo uid que aparece nos arquivos de dados, o que está no Neo4j
(título, resumo) e no gabarito dos autores (palavras-chave). A seleção dos casos
é feita depois, fora do contêiner (`exemplos.py`), só com este JSON e os dados.

Uso (contêiner):
    python3 scripts/experimentos/obras_info.py dados/*.json --saida dados/obras_info.json
"""
from __future__ import annotations

import argparse
import json
import sys

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

from modelos_extracao import _driver  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--gabarito", action="append",
                    default=[], help="gabarito(s) dos autores (repetível)")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    uids: set[str] = set()
    for f in a.arquivos:
        d = json.load(open(f, encoding="utf-8"))
        if not isinstance(d, dict):
            continue
        for c in d.get("celulas") or d.get("resultados") or []:
            uids.update(p.partition("|")[0] for p in c.get("_pares", []))
            uids.update(c.get("_tam", {}))
    uids = {u for u in uids if not u.startswith("doc")}   # documentos longos não estão no grafo

    gab: dict[str, dict] = {}
    for g in a.gabarito:
        gab.update(json.load(open(g, encoding="utf-8"))["gabarito"])

    driver = _driver()
    # O uid é o ontologyId; sem ele, a amostra usou o id interno do nó (modelos_extracao.amostra).
    ret = ("OPTIONAL MATCH (p:Professor)-[:PRODUZIU]->(x) "
           "RETURN u AS uid, x.titulo AS titulo, coalesce(x.abstract,'') AS resumo, "
           "collect(DISTINCT p.nome) AS professores")
    with driver.session() as s:
        linhas = s.run("UNWIND $U AS u MATCH (x:Producao) WHERE x.ontologyId = u " + ret,
                       U=sorted(uids)).data()
        achados = {r["uid"] for r in linhas}
        internos = sorted(u for u in uids - achados if u.isdigit())
        linhas += s.run("UNWIND $U AS u MATCH (x:Producao) WHERE id(x) = toInteger(u) " + ret,
                        U=internos).data()
    info = {}
    for r in linhas:
        info[r["uid"]] = {"titulo": r["titulo"], "resumo": r["resumo"],
                          "professores": r["professores"],
                          "kw_autor": gab.get(r["uid"], {}).get("kw", [])}
    json.dump(info, open(a.saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d obras (%d com palavras-chave do autor) → %s"
          % (len(info), sum(1 for v in info.values() if v["kw_autor"]), a.saida))
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
