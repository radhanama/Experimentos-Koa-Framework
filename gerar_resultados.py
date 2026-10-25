# -*- coding: utf-8 -*-
"""Gera RESULTADOS.md: UMA tabela com todas as células de todos os experimentos —
condições (amostra, modelo, prompt, vocabulário, texto, lote) e resultados
(cobertura, conceitos, controlados, tokens, US$, acerto contra o autor, núcleo).

Fontes: dados/*.json (células), dados/aval_autor.json (gabarito dos autores,
gerado no contêiner por `gabarito_autores.py avaliar --json`) e o núcleo dos
modelos fortes, calculado aqui com `centralidade.contra_nucleo_fixo`.

    python3 gerar_resultados.py
"""
from __future__ import annotations

import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "codigo", "experimentos"))
from centralidade import contra_nucleo_fixo  # noqa: E402
from gerar_anexos import EXPERIMENTOS, PRECOS, celulas, curto, num  # noqa: E402

FORTES = {"gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-3.5-flash"}
LIMIAR = 0.75
# Amostra de cada arquivo e de onde vem o núcleo dela (células fortes, padrão, emb30).
AMOSTRA = {
    "ruido_extracao.json": ("ruído", None),
    "grade_vocab.json": ("Q3", "grade_vocab.json"),
    "cen_afinar.json": ("Q3", "grade_vocab.json"),
    "cen_prompts.json": ("Q3", "grade_vocab.json"),
    "cen_ruido_modelos.json": ("Q3", "grade_vocab.json"),
    "cen_local.json": ("Q3", "grade_vocab.json"),
    "cen_votacao.json": ("Q3", "grade_vocab.json"),
    "cen_validar_local.json": ("Q4", "q4_resumo.json"),
    "cen_psicologia_local.json": ("Psicologia", None),
    "grade_contexto.json": ("contexto", None),
    "q4_titulo.json": ("Q4", "q4_resumo.json"),
    "q4_resumo.json": ("Q4", "q4_resumo.json"),
    "q6_prompt_central.json": ("Q4", "q4_resumo.json"),
    "cen_validar.json": ("Q4", "q4_resumo.json"),
    "cen_ontologia.json": ("Q4", "q4_resumo.json"),
    "cen_texto.json": ("texto longo", None),
    "cen_tese.json": ("tese", None),
    "cen_proposta.json": ("proposta", None),
    "cen_tese_pedacos_l1.json": ("tese", None),
    "cen_tese_pedacos_l8.json": ("tese", None),
    "cen_psicologia.json": ("Psicologia", None),
    "e2e_kb_25lite_padrao_v1.json": ("CC inteira", None),
    "e2e_kb_25lite_top3.json": ("CC inteira", None),
    "e2e_kb_31lite_central_nenhum.json": ("CC inteira", None),
}


def carregar(arq):
    caminho = os.path.join(AQUI, "dados", arq)
    return json.load(open(caminho, encoding="utf-8")) if os.path.exists(caminho) else None


def custo(c):
    """US$ pelos tokens REAIS; None quando a célula é anterior à captura de tokens."""
    if not c.get("tokens_entrada"):
        return None
    e, s, _ = PRECOS.get(c["modelo"], (None, None, None))
    if e is None:
        return None
    saida = c.get("tokens_saida", 0) + c.get("tokens_raciocinio", 0)
    return (c["tokens_entrada"] * e + saida * s) / 1e6


def chave(arq, c):
    return (arq, c["modelo"], c.get("prompt", "padrao"), str(c.get("vocab")),
            str(c.get("texto")), str(c.get("lote")), c.get("rep", "r1"))


def main():
    aval = {}
    for r in json.load(open(os.path.join(AQUI, "dados", "aval_autor.json"))) \
            if os.path.exists(os.path.join(AQUI, "dados", "aval_autor.json")) else []:
        if r["limiar"] == LIMIAR:
            aval[(r["arquivo"], r["modelo"], r["prompt"], str(r["vocab"]), str(r["texto"]),
                  str(r["lote"]), r["rep"])] = r

    nucleos = {}
    for fonte in {f for _, f in AMOSTRA.values() if f}:
        d = carregar(fonte)
        if d:
            nucleos[fonte] = [c for c in celulas(d) if c["modelo"] in FORTES
                              and c.get("prompt", "padrao") == "padrao"
                              and c.get("vocab", "emb30") == "emb30"]

    out = ["# Resultados — todas as células de todos os experimentos", "",
           "_Gerado por `gerar_resultados.py` a partir de `dados/`. Não editar à mão._", "",
           "Condições: `amostra` (METODOLOGIA §5), `prompt` (Anexo B; `+completar` = 2ª "
           "passagem dirigida), `vocab` (B.3), `texto` (corte do resumo), `lote` (obras por "
           "chamada), `rep` (repetição). Resultados: `cob` cobertura; `c/obra` pares por obra "
           "distinta; `ctr` conceitos controlados distintos; tokens reais (entrada / saída + "
           "raciocínio, em mil); `US$` pelo Anexo E (— = rodada anterior à captura de tokens); "
           "autor = recall / precisão / acerta contra as palavras-chave do autor, limiar %s, e "
           "n obras com gabarito; núcleo = acerta / recall do núcleo dos 3 fortes "
           "(\\* célula que compõe o próprio núcleo). Ruído: ~2pp nas métricas do autor; "
           "agregado > ~4pp é sinal." % num(LIMIAR), ""]
    cab = ("| amostra | modelo | prompt | vocab | texto | lote | rep | cob | c/obra | ctr | "
           "tokens mil | US$ | autor rec / prec / acerta (n) | núcleo acerta / recall |")
    for arq, nome in EXPERIMENTOS + [("cascata_vocab_2.5-flash.json", "Passo 12 — cascata → 2.5-flash"),
                                     ("cascata_vocab_3.5-flash.json", "Passo 12 — cascata → 3.5-flash"),
                                     ("cascata_vocab_35lite.json", "Passo 12 — cascata 3.5-lite → 2.5-lite"),
                                     ("baseline_cso.json", "Passo 14 — CSO Classifier (sem LLM)")]:
        d = carregar(arq)
        if d is None:
            continue
        amostra, fonte = AMOSTRA.get(arq, ("Q3", None))     # cascata e CSO: amostra Q3
        cels = celulas(d)
        nuc = {}
        if fonte and nucleos.get(fonte):
            avaliaveis = [c for c in cels if c.get("_pares")]
            for c, r in zip(avaliaveis, contra_nucleo_fixo(avaliaveis, nucleos[fonte], 2)):
                no_proprio = (arq == fonte and c in nucleos[fonte])
                nuc[id(c)] = "%s%s / %s" % (num(r["acerta_nucleo"]), "\\*" if no_proprio else "",
                                            num(r["recall_nucleo"]))
        out += ["## %s" % nome, "", "`dados/%s`" % arq, "", cab, "|" + "---|" * 14]
        for c in cels:
            n = c.get("obras_distintas") or c.get("obras_enviadas") or 0
            pares = len(c.get("_pares", []))
            a = aval.get(chave(arq, c))
            us = custo(c)
            tok = ("%.0f / %.0f" % (c["tokens_entrada"] / 1e3,
                                    (c.get("tokens_saida", 0) + c.get("tokens_raciocinio", 0)) / 1e3)
                   if c.get("tokens_entrada") else "—")
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                amostra, curto(c.get("modelo", "?")), c.get("prompt", "padrao"), c.get("vocab", ""),
                c.get("texto", ""), c.get("lote", ""), c.get("rep", "r1"),
                num(c["cobertura"]) if "cobertura" in c else "—",
                num(pares / n) if n and pares else "—",
                c.get("controlados", "—"), tok,
                ("%.3f" % us).replace(".", ",") if us is not None else "—",
                "%s / %s / %s (%d)" % (num(a["rec"]), num(a["prec"]), num(a["acerta"]),
                                       a["obras_gabarito"]) if a else "—",
                nuc.get(id(c), "—")))
        out.append("")
    with open(os.path.join(AQUI, "RESULTADOS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("RESULTADOS.md:", sum(1 for l in out if l.startswith("| ") and "---" not in l), "linhas de tabela")


if __name__ == "__main__":
    main()
