# -*- coding: utf-8 -*-
"""Cenários de extração: tamanho do texto × quanto da ontologia vai no prompt.

Cada célula é «modelo;vocab;texto;prompt» e roda sobre a MESMA amostra. Grava a
cada célula e retoma com --retomar (o arquivo de saída é a fonte da verdade).

  texto  titulo | resumo:300 | resumo:1200 | resumo:integral
  vocab  nenhum | embN (N vizinhos por embedding) | controlada (CSO+VIVO inteiras) | tudo

Uso (dentro do contêiner):
    python3 scripts/experimentos/cenarios.py --resumo-min 2000 --min-obras 5 \
        --celulas "gemini-2.5-flash-lite;emb30;titulo;padrao,..." --saida /tmp/cen.json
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--celulas", required=True, help="modelo;vocab;texto;prompt separados por vírgula")
    ap.add_argument("--amostra", type=int, default=4)
    ap.add_argument("--max-obras", type=int, default=40)
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--resumo-min", type=int, default=0)
    ap.add_argument("--min-obras", type=int, default=10)
    ap.add_argument("--so-com-resumo", action="store_true")
    ap.add_argument("--lote", type=int, default=80)
    ap.add_argument("--documento", help="texto longo (.txt) tratado como UMA obra; o corte "
                    "resumo:N mede o que acontece com texto de ordem de grandeza maior")
    ap.add_argument("--pedaco", type=int, default=0,
                    help="com --documento: corta o texto em pedaços de N caracteres, cada um "
                    "uma «obra» (doc_000, doc_001…) — a alternativa a mandar o texto inteiro")
    ap.add_argument("--titulo-doc", default="")
    ap.add_argument("--professor-doc", default="", help="dá o domínio (área) do documento")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--retomar", action="store_true")
    a = ap.parse_args()

    from configuracao import chaves_gemini
    chave_gemini = chaves_gemini()[0]
    driver = _driver()
    if a.documento:
        texto_doc = " ".join(open(a.documento, encoding="utf-8").read().split())
        if a.pedaco:
            obras_doc = [{"uid": "doc_%03d" % i, "titulo": a.titulo_doc,
                          "abstract": texto_doc[ini:ini + a.pedaco]}
                         for i, ini in enumerate(range(0, len(texto_doc), a.pedaco))]
        else:
            obras_doc = [{"uid": "doc", "titulo": a.titulo_doc, "abstract": texto_doc}]
        dados = [{"professor": a.professor_doc, "obras": obras_doc}]
    else:
        dados = amostra(driver, a.amostra, a.max_obras, a.area,
                        so_resumo=a.so_com_resumo or bool(a.resumo_min),
                        resumo_min=a.resumo_min, min_obras=a.min_obras)
    obras = sum(len(d["obras"]) for d in dados)
    # 5º campo opcional = repetição («r2», «r3»): mesma condição rodada de novo
    # (votação, piso de ruído) sem colidir com a chave da 1ª.
    plano = [tuple((c.split(";") + ["r1"])[:5]) for c in a.celulas.split(",") if c.strip()]

    feitas: dict[str, dict] = {}
    if a.retomar and os.path.exists(a.saida):
        for c in json.load(open(a.saida, encoding="utf-8"))["celulas"]:
            feitas[";".join((c["modelo"], c["vocab"], c["texto"], c.get("prompt", "padrao"),
                             c.get("rep", "r1")))] = c
    print("amostra: %d professores, %d obras | %d células (%d feitas)"
          % (len(dados), obras, len(plano), len(feitas)), flush=True)

    for i, (modelo, vocab, texto, prompt, rep) in enumerate(plano, 1):
        k = ";".join((modelo, vocab, texto, prompt, rep))
        if k in feitas:
            continue
        print("[%2d/%d] %s" % (i, len(plano), k), flush=True)
        prov, precisa = provedor_de(modelo)
        try:
            r = rodar(modelo, dados, driver, vocab=vocab, texto=texto, lote=a.lote,
                      provider=prov, api_key=chave_gemini if precisa else "", prompt=prompt)
        except Exception as exc:
            r = {"modelo": modelo, "vocab": vocab, "texto": texto, "prompt": prompt,
                 "erro": str(exc)[:200], "_pares": []}
            print("        ! %s" % r["erro"][:100], flush=True)
        else:
            print("        fatos=%-5d conceitos=%-4d controlados=%-4d cobertura=%.2f tok_máx=%-7d %.0fs"
                  % (r["fatos"], r["conceitos"], r["controlados"], r["cobertura"],
                     r["tokens_est_max"], r["segundos"]), flush=True)
        r["rep"] = rep
        feitas[k] = r
        json.dump({"gerado_em": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "amostra": {"professores": len(dados), "obras": obras, "area": a.area,
                               "max_obras": a.max_obras, "resumo_min": a.resumo_min},
                   "celulas": list(feitas.values())},
                  open(a.saida, "w"), ensure_ascii=False, indent=1)
    print("FIM %d células — %s" % (len(feitas), a.saida), flush=True)
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
