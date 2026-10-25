# -*- coding: utf-8 -*-
"""KB variante: a base de produção com os fatos de produção de UMA área reextraídos.

Para o teste fim a fim (o modelo fraco muda a RESPOSTA da busca?): reextrai todas
as obras dos professores da área com `--modelo`/`--prompt`, tira da KB de produção
todo fato binário cujo 1º argumento é uma dessas obras e põe os novos no lugar. O
resto da KB (projetos, bancas, disciplinas, TBox) fica igual — a diferença entre
as variantes é só o extrator.

Controle obrigatório: a mesma reextração com o modelo de PRODUÇÃO (reextrair já
muda a base — piso de ruído ~0,68 por par).

Uso (contêiner):
    python3 scripts/experimentos/kb_variante.py --modelo gemini-3.5-flash-lite --prompt central \
        --saida /tmp/kb_35lite_central.pl
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

from modelos_extracao import _driver, amostra, provedor_de, rodar   # noqa: E402

KB_PRODUCAO = "/app/output/koa_academic/KOA_academic_kb.pl"
FATO_BINARIO = re.compile(r"^\s*[a-z_]\w*\(\s*'([^']*)'\s*,\s*'(?:[^'\\]|\\.)*'\s*\)\s*\.\s*$")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo")
    ap.add_argument("--prompt", default="padrao")
    ap.add_argument("--vocab", default="emb30")
    ap.add_argument("--lote", type=int, default=80)
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--kb", default=KB_PRODUCAO)
    ap.add_argument("--saida")
    ap.add_argument("--apagar", metavar="ETIQUETA",
                    help="só apaga do grafo os conceitos crescidos com esta etiqueta e sai")
    a = ap.parse_args()
    if a.apagar:
        driver = _driver()
        with driver.session() as s:
            n = s.run("MATCH (o:OntologyClass {experimento: $etq}) WITH o, o.label AS l "
                      "DETACH DELETE o RETURN count(l) AS n", etq=a.apagar).single()["n"]
        print("apagados %d conceitos de %s" % (n, a.apagar))
        return 0
    if not a.saida or not a.modelo:
        ap.error("--modelo e --saida são obrigatórios (salvo com --apagar)")

    from configuracao import chaves_gemini
    driver = _driver()
    dados = amostra(driver, 1000, 100000, a.area, min_obras=1)
    uids = {o["uid"] for d in dados for o in d["obras"]}
    print("área %s: %d professores, %d obras distintas" % (a.area, len(dados), len(uids)), flush=True)

    prov, precisa = provedor_de(a.modelo)
    t0 = time.time()
    r = rodar(a.modelo, dados, driver, vocab=a.vocab, texto="titulo+resumo", lote=a.lote,
              provider=prov, api_key=chaves_gemini()[0] if precisa else "",
              prompt=a.prompt, guardar_linhas=True, apagar_crescidos=False)
    novas = sorted(set(r["_linhas"]))
    print("extração: %d fatos, cobertura %.2f, %.0f min" % (len(novas), r["cobertura"],
                                                          (time.time() - t0) / 60), flush=True)

    tirados = 0
    with open(a.kb, encoding="utf-8") as f, open(a.saida, "w", encoding="utf-8") as out:
        for ln in f:
            m = FATO_BINARIO.match(ln)
            if m and m.group(1) in uids:
                tirados += 1
                continue
            out.write(ln)
        out.write("\n%% ── fatos de produção reextraídos: %s/%s (%s) ──\n"
                  % (a.modelo, a.prompt, a.area))
        for ln in novas:
            out.write(ln.rstrip() + "\n")
    resumo = {k: v for k, v in r.items() if not k.startswith("_")}
    resumo.update({"fatos_tirados": tirados, "fatos_postos": len(novas), "kb": a.saida})
    json.dump(resumo, open(a.saida + ".json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(resumo, ensure_ascii=False), flush=True)
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
