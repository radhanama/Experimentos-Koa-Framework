"""Baseline sem LLM: o CSO Classifier (Salatino et al., 2019) nas mesmas obras.

Roda FORA do contêiner, num ambiente próprio (`pip install cso-classifier` +
`python -m spacy download en_core_web_sm`). Lê {amostra: {uid: {title, abstract}}}
e grava uma célula por amostra no formato das outras (`_pares` uid|conceito), para
as mesmas medidas (núcleo, gabarito dos autores).

Uso: python baseline_cso.py obras_amostras.json saida.json
"""
import json
import sys
import time

from cso_classifier import CSOClassifier


def main() -> None:
    obras = json.load(open(sys.argv[1]))
    cc = CSOClassifier(modules="both", enhancement="no", explanation=False)
    celulas = []
    for nome, docs in obras.items():
        t0 = time.time()
        res = cc.batch_run({u: {"title": d["title"], "abstract": d["abstract"], "keywords": ""}
                            for u, d in docs.items()})
        pares = sorted({"%s|%s" % (u, c.replace(" ", "_"))
                        for u, r in res.items() for c in (r.get("union") or [])})
        com = {p.split("|")[0] for p in pares}
        celulas.append({"modelo": "cso-classifier", "amostra_nome": nome, "vocab": "cso",
                        "texto": "titulo+resumo", "prompt": "-", "lote": 0,
                        "obras_distintas": len(docs), "cobertura": round(len(com) / len(docs), 3),
                        "conceitos": len({p.split("|")[1] for p in pares}),
                        "segundos": round(time.time() - t0, 1), "_pares": pares,
                        "_tam": {u: len(d["abstract"]) for u, d in docs.items()}})
        print(nome, len(docs), "obras;", len(pares), "pares; cobertura", celulas[-1]["cobertura"],
              "; %.0fs" % celulas[-1]["segundos"], flush=True)
    json.dump({"celulas": celulas}, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
