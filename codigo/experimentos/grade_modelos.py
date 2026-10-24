# -*- coding: utf-8 -*-
"""Varredura modelo × tamanho de texto × vocabulário — a tabela de limites.

Para cada modelo, percorre as condições e registra onde a qualidade cai. É o
que responde, por modelo: **que tamanho de entrada ele aguenta** e **se precisa
do vocabulário reduzido por embedding** ou tolera a ontologia inteira no prompt.

Duas etapas, para não gastar chamada à toa:

  A. limite de texto   vocabulário fixo (emb30), lote ∈ {20, 80, 200}
  B. vocabulário       lote fixo (80), vocabulário ∈ {emb30, nenhum, grande:N}

Cada célula é uma linha no JSON de saída, e o arquivo é regravado a cada
célula — a varredura pode ser interrompida e retomada (células já feitas são
puladas com --retomar).

Uso (dentro do contêiner):
    python3 scripts/experimentos/grade_modelos.py \
        --modelos gemini-2.5-flash-lite,gemini-3.1-flash-lite,gemini-3.5-flash \
        --amostra 3 --max-obras 40 --saida /tmp/grade.json [--retomar] [--etapa A|B|AB]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

from modelos_extracao import _driver, amostra, provedor_de, rodar   # noqa: E402

LOTES = [20, 80, 200]
VOCABS = ["emb30", "nenhum", "grande:2000"]


def chave(modelo: str, vocab: str, texto: str, lote: int) -> str:
    return "%s|%s|%s|%d" % (modelo, vocab, texto, lote)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelos", required=True)
    ap.add_argument("--amostra", type=int, default=3)
    ap.add_argument("--max-obras", type=int, default=40)
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--texto", default="titulo+resumo")
    ap.add_argument("--etapa", default="AB", choices=["A", "B", "AB"])
    ap.add_argument("--lotes", default="20,80,200",
                    help="lotes da etapa A; só têm efeito se max-obras > lote")
    ap.add_argument("--vocabs", default=",".join(VOCABS))
    ap.add_argument("--saida", default="/tmp/grade_modelos.json")
    ap.add_argument("--retomar", action="store_true")
    a = ap.parse_args()

    from configuracao import chaves_gemini
    chave_gemini = chaves_gemini()[0]
    driver = _driver()
    dados = amostra(driver, a.amostra, a.max_obras, a.area)
    obras = sum(len(d["obras"]) for d in dados)

    feitas: dict[str, dict] = {}
    if a.retomar and os.path.exists(a.saida):
        for c in json.load(open(a.saida, encoding="utf-8")).get("celulas", []):
            feitas[chave(c["modelo"], c["vocab"], c["texto"], c["lote"])] = c
        print("retomando: %d células já feitas" % len(feitas), flush=True)

    modelos = [m.strip() for m in a.modelos.split(",") if m.strip()]
    lotes = [int(x) for x in a.lotes.split(",") if x.strip()]
    vocabs = [v.strip() for v in a.vocabs.split(",") if v.strip()]
    plano: list[tuple[str, str, int]] = []
    for m in modelos:
        if "A" in a.etapa:
            plano += [(m, "emb30", l) for l in lotes]
        if "B" in a.etapa:
            plano += [(m, v, 80) for v in vocabs if not ("A" in a.etapa and v == "emb30")]

    print("amostra: %d professores, %d obras | %d células" % (len(dados), obras, len(plano)),
          flush=True)
    t0 = time.time()
    for i, (modelo, vocab, lote) in enumerate(plano, 1):
        k = chave(modelo, vocab, a.texto, lote)
        if k in feitas:
            print("[%2d/%d] %s  (já feita)" % (i, len(plano), k), flush=True)
            continue
        prov, precisa = provedor_de(modelo)
        print("[%2d/%d] %-24s vocab=%-12s lote=%-4d" % (i, len(plano), modelo[:24], vocab, lote),
              flush=True)
        try:
            r = rodar(modelo, dados, driver, vocab=vocab, texto=a.texto, lote=lote,
                      provider=prov, api_key=chave_gemini if precisa else "")
        except Exception as exc:
            r = {"modelo": modelo, "vocab": vocab, "texto": a.texto, "lote": lote,
                 "erro": str(exc)[:160], "_pares": []}
            print("        ! %s" % r["erro"][:90], flush=True)
        else:
            print("        fatos=%-5d conceitos=%-4d controlados=%3.0f%% cobertura=%.2f "
                  "tok_máx=%-7d %.0fs"
                  % (r["fatos"], r["conceitos"], 100 * r["pct_controlado"], r["cobertura"],
                     r["tokens_est_max"], r["segundos"]), flush=True)
        feitas[k] = r
        json.dump({"gerado_em": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "amostra": {"professores": len(dados), "obras": obras,
                               "area": a.area, "max_obras": a.max_obras},
                   "celulas": list(feitas.values())},
                  open(a.saida, "w"), ensure_ascii=False, indent=1)

    print("\n%-24s %-12s %5s %7s %9s %11s %9s %8s" %
          ("modelo", "vocab", "lote", "fatos", "conceitos", "controlados", "cobertura", "tok_máx"))
    for c in feitas.values():
        if c.get("erro"):
            print("%-24s %-12s %5d  ERRO: %s" % (c["modelo"][:24], c["vocab"], c["lote"], c["erro"][:46]))
            continue
        print("%-24s %-12s %5d %7d %9d %10.0f%% %9.2f %8d"
              % (c["modelo"][:24], c["vocab"], c["lote"], c["fatos"], c["conceitos"],
                 100 * c["pct_controlado"], c["cobertura"], c["tokens_est_max"]))
    print("\n%d células em %.0f min — SALVO: %s" % (len(feitas), (time.time()-t0)/60, a.saida))
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
