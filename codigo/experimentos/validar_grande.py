# -*- coding: utf-8 -*-
"""Validação maior: obras COM palavra-chave do autor, de docentes fora do ajuste e da validação.

A amostra é fixada por regra, antes de rodar (27/11/2026):
  * docentes de Ciência da Computação com palavra-chave no gabarito, MENOS os que já
    apareceram no ajuste ou na validação (lista em --fora-docentes);
  * em ordem alfabética, até --por-docente obras de cada um, em ordem de uid, só obras do
    gabarito e fora de --fora-uids, até completar --obras.
As células rodam por `cenarios.py`, sem mudar nada dele: só a função de amostra é trocada.

    python3 validar_grande.py --gabarito gab_cc.json --fora-uids uids_usados.json \
        --obras 300 --por-docente 30 --celulas "..." --saida /tmp/aval/cen_validar_grande.json --retomar
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

FORA_DOCENTES = ["Marley Maria Bernardes Rebuzzi Vellasco", "Alberto Barbosa Raposo",
                 "Marco Aurelio Cavalcanti Pacheco", "Marcelo Gattass",
                 "Luiz Fernando Campos Ramos Martha", "Karla Tereza Figueiredo Leite"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gabarito", required=True)
    ap.add_argument("--fora-uids", required=True)
    ap.add_argument("--obras", type=int, default=300)
    ap.add_argument("--por-docente", type=int, default=30)
    ap.add_argument("--so-amostra", action="store_true", help="só monta e mostra a amostra")
    a, resto = ap.parse_known_args()

    gab = json.load(open(a.gabarito))["gabarito"]
    fora = set(json.load(open(a.fora_uids)))
    por = defaultdict(list)
    for uid, g in gab.items():
        if uid not in fora and g["professor"] not in FORA_DOCENTES:
            por[g["professor"]].append(uid)

    import cenarios
    from modelos_extracao import _driver
    driver = _driver()
    dados, total = [], 0
    with driver.session() as s:
        for nome in sorted(por):
            if total >= a.obras:
                break
            uids = sorted(por[nome])[:min(a.por_docente, a.obras - total)]
            obras = s.run(
                "MATCH (x:Producao) WHERE coalesce(x.ontologyId, toString(id(x))) IN $u "
                "AND x.titulo IS NOT NULL "
                "RETURN coalesce(x.ontologyId, toString(id(x))) AS uid, x.titulo AS titulo, "
                "coalesce(x.abstract,'') AS abstract ORDER BY uid", u=uids).data()
            if len(obras) >= 5:
                dados.append({"professor": nome, "obras": obras})
                total += len(obras)
    driver.close()
    print("amostra: %d docentes, %d obras, %d com resumo" % (
        len(dados), total, sum(1 for d in dados for o in d["obras"] if o["abstract"])), flush=True)
    for d in dados:
        print("   %-45s %d" % (d["professor"], len(d["obras"])), flush=True)
    if a.so_amostra:
        return 0
    cenarios.amostra = lambda *args, **kw: dados
    sys.argv = [sys.argv[0]] + resto
    return cenarios.main()


if __name__ == "__main__":
    raise SystemExit(main())
