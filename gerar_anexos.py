# -*- coding: utf-8 -*-
"""Gera ANEXOS.md a partir de prompts/ e dados/ — nada é copiado à mão.

    python3 gerar_anexos.py
"""
from __future__ import annotations

import glob
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "codigo", "experimentos"))
import modelos_extracao as mx  # noqa: E402  (só stdlib no topo do módulo)
from modelos_extracao import VARIANTES  # noqa: E402

MODELOS = ["gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-3.5-flash",
           "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemma-4-26b-a4b-it", "gemma-4-31b-it",
           "gemma4:e4b", "gemma3:4b", "llama3.2:3b", "qwen2.5:3b-instruct-q8_0", "qwen2.5:0.5b"]
# US$ por 1M tokens (entrada, saída), ai.google.dev/gemini-api/docs/pricing, out/2026.
# Tokens de raciocínio são cobrados como saída.
PRECOS = {
    "gemini-2.5-flash-lite": (0.10, 0.40, "ai.google.dev"),
    "gemini-2.5-flash": (0.30, 2.50, "ai.google.dev"),
    "gemini-3.1-flash-lite": (0.25, 1.50, "ai.google.dev"),
    "gemini-3.5-flash-lite": (0.30, 2.50, "ai.google.dev"),
    "gemini-3-flash": (0.50, 3.00, "ai.google.dev"),
    "gemini-2.5-pro": (1.25, 10.00, "ai.google.dev"),
    "gemini-3.5-flash": (1.50, 9.00, "fonte secundária — conferir"),
}
# Arquivo de dados → experimento do artigo (seção de notas/artigo-modelos.md).
EXPERIMENTOS = [
    ("ruido_extracao.json", "Piso de ruído (mesmo modelo 3×)"),
    ("grade_vocab.json", "Q3 — vocabulário no contexto"),
    ("grade_contexto.json", "Q2/Q4 — obras por chamada (lote)"),
    ("q4_titulo.json", "Q4 — só título"),
    ("q4_resumo.json", "Q4 — título + resumo"),
    ("q6_prompt_central.json", "Q6 — prompt «central»"),
    ("cen_texto.json", "Passo 8 / F1 — tamanho do texto"),
    ("cen_ontologia.json", "Passo 8 / F2 — quanto da ontologia"),
    ("cen_tese.json", "Passo 8 / F3 — tese inteira (Seabra, 2026)"),
    ("cen_proposta.json", "Passo 8 / F4 — proposta de tese"),
    ("cen_tese_pedacos_l1.json", "Passo 8 / F5 — tese em pedaços, lote 1"),
    ("cen_tese_pedacos_l8.json", "Passo 8 / F5 — tese em pedaços, lote 8"),
    ("cen_afinar.json", "Passo 17 — afinação do prompt por modelo (v1, isolada)"),
    ("cen_ruido_modelos.json", "Passo 17 — piso de ruído por modelo (r2, r3)"),
    ("cen_validar.json", "Passo 17 — validação dos vencedores (amostra Q4)"),
    ("cen_local.json", "Passo 19 — modelos LOCAIS (Ollama, só GPU): afinação e formato"),
    ("cen_validar_local.json", "Passo 19 — modelos locais: validação (amostra Q4)"),
    ("cen_psicologia_local.json", "Passo 19 — modelos locais: Psicologia"),
    ("cen_votacao.json", "Passo 15 — votação (r2, r3 dos vencedores)"),
    ("cen_prompts.json", "Passos 15/17 — prompt por modelo e votação"),
    ("cen_psicologia.json", "Passo 18 — outra área (Psicologia)"),
    ("e2e_kb_25lite_padrao_v1.json", "Passo 11 — KB fim a fim, controle (2.5-flash-lite, padrão)"),
    ("e2e_kb_25lite_top3.json", "Passo 11 — KB fim a fim, 2.5-flash-lite + top3"),
    ("e2e_kb_31lite_central_nenhum.json", "Passo 11 — KB fim a fim, 3.1-flash-lite + central/nenhum"),
]


def ler(nome):
    with open(os.path.join(AQUI, nome), encoding="utf-8") as f:
        return f.read()


def celulas(d):
    if isinstance(d, dict) and "modelo" in d and "celulas" not in d:
        return [d]                      # resumo de uma KB variante
    return d.get("celulas") or d.get("resultados") or []


def curto(m):
    return m.replace("gemini-", "")


def num(x, casas=2):
    return ("%%.%df" % casas % x).replace(".", ",")


def secao_parametros(out):
    out += ["## Anexo A — Parâmetros fixos em todos os experimentos", "",
            "| parâmetro | valor | onde |", "|---|---|---|",
            "| temperatura | 0,2 | `koa.features.answer_enhancer.service` (produção) |",
            "| formato da resposta | `responseMimeType: application/json` | idem |",
            "| obras por chamada (lote) | 80, salvo quando o lote é o fator medido | `KOA_ENRICH_BATCH` |",
            "| resumo por obra | cortado em 1.200 caracteres, salvo `resumo:N`/`integral` | `academic_role_extractor.py` |",
            "| candidatos do vocabulário | 30 por embedding (`emb30`) sobre nome + área + títulos (≤ 6.000 car.), "
            "com limiar de similaridade — por isso `emb30` rende ~20 | `ontologies.growth.embedding_candidates` |",
            "| mapeamento ao vocabulário | depois da extração, por embedding; o que não casa vira conceito «crescido» | `resolve_or_grow_concepts` |",
            "| papéis aceitos | só os 6 declarados na ontologia; o resto é descartado e contado em `papel_fora` | `semantic_roles.py` |",
            "| tokens | os reais cobrados (`usageMetadata`), inclusive raciocínio, a partir de 24/10/2026 | `modelos_extracao.py` |",
            ""]


def secao_prompts(out):
    indice = json.loads(ler("prompts/indice.json"))
    out += ["## Anexo B — Prompts de extração", "",
            "O prompt é um JSON com três chaves: `instrucao` (o texto abaixo), "
            "`conceitos_da_ontologia` (a lista de candidatos, conforme o modo de vocabulário) e "
            "`trabalhos` (uid, título e resumo de cada obra do lote). Exemplo real: professor "
            "**%s**, %d obras. Os prompts inteiros, como foram para a API, estão em `prompts/`."
            % (indice["professor_exemplo"], len(indice["obras_exemplo"])), "",
            "### B.1 Instrução padrão (a de produção)", "", "```text",
            ler("prompts/instrucao_padrao.txt").rstrip(), "```", ""]
    out += ["### B.2 Variantes — o que cada uma troca", "",
            "Cada variante substitui trechos EXATOS da instrução padrão (se o trecho não for "
            "achado, o experimento para com erro, para não rodar um prompt diferente do declarado).", ""]
    for v in sorted(VARIANTES):
        out += ["#### `%s`" % v, ""]
        for velho, novo in VARIANTES[v]:
            out += ["- sai: «%s»" % velho.strip(), "- entra: «%s»" % novo.strip()]
        out += ["", "<details><summary>instrução completa «%s»</summary>" % v, "", "```text",
                ler("prompts/instrucao_%s.txt" % v).rstrip(), "```", "", "</details>", ""]
    out += ["### B.3 Modos de vocabulário (`conceitos_da_ontologia`)", "",
            "| modo | o que vai no prompt | candidatos no exemplo | prompt inteiro (car.) |",
            "|---|---|---|---|"]
    desc = {"nenhum": "lista vazia (o modelo extrai livre; mapeia-se depois)",
            "emb10": "10 vizinhos por embedding", "emb30": "30 vizinhos (produção)",
            "emb100": "100 vizinhos", "emb300": "300 vizinhos",
            "controlada": "a ontologia controlada inteira (CSO + VIVO), uma grafia por rótulo",
            "tudo": "o vocabulário inteiro, inclusive conceitos crescidos"}
    arqs = indice["arquivos"]
    for modo in ["nenhum", "emb10", "emb30", "emb100", "emb300", "controlada", "tudo"]:
        p = arqs.get("prompt_padrao__%s.json" % modo, {})
        out.append("| `%s` | %s | %s | %s |" % (modo, desc[modo], p.get("candidatos", "—"),
                                               "{:,}".format(p.get("caracteres", 0)).replace(",", ".")))
    out += ["", "As listas completas de `controlada` e `tudo` estão em `prompts/vocab_*.txt`.", "",
            "### B.4 Papéis semânticos (lidos da ontologia, entram em toda instrução)", "",
            "```text", ler("prompts/papeis.txt").rstrip(), "```", ""]
    out += ["### B.5 Complemento dirigido (sufixo `+completar`)", "",
            "Depois da 1ª passagem, uma regra sem LLM acha o que falta em cada obra; só essas "
            "obras voltam ao MESMO modelo, cada uma com `ja_extraido` e `falta`, e o texto abaixo "
            "vem antes da instrução da variante.", "",
            "| regra | quando | `falta` |", "|---|---|---|",
            "| 1 | obra devolvida sem conceito | %s |" % mx.FALTA_CENTRAL,
            "| 2 | resumo ≥ %d car. e 1 conceito só | %s |" % (mx.RESUMO_MIN, mx.FALTA_SECUNDARIOS),
            "| 3 | resumo ≥ %d car., ≥ 2 conceitos, nenhum `usa_metodo` | %s |" % (mx.RESUMO_MIN, mx.FALTA_METODO),
            "", "```text", mx._COMPLETAR.strip(), "```", ""]
    out += ["### B.6 Modificadores de formato e de execução", "",
            "Combinam-se com qualquer variante pelo nome da célula (`variante+mod+mod`).", "",
            "| modificador | o que muda | por quê |", "|---|---|---|",
            "| `+idcurto` | as obras viram `t1, t2…` no prompt; a resposta é traduzida de volta para o uid real | uid de 16 caracteres é difícil de copiar |",
            "| `+loteN` | N obras por chamada (só nesta célula) | lote de 80 sobrecarrega/corta a resposta |",
            "| `+tX` | temperatura X (produção: 0,2) | sensibilidade à amostragem |",
            "| `+pensar:minimal` | Gemini/Gemma via API: `thinkingLevel=minimal`; Ollama: `think=false` | custo e respostas vazias de modelo que raciocina |",
            "| `+pensar:low` | `thinkingLevel=low` (família 3.x) | custo |",
            "| `+completar` | 2ª passagem dirigida por lacuna (B.5) | obras vazias ou incompletas |",
            ""]


def secao_prompt_por_modelo(out):
    out += ["## Anexo C — Que prompt cada modelo recebeu, em cada experimento", "",
            "Uma linha por célula. `vocab`/`texto` seguem os modos do Anexo B; `rep` é a "
            "repetição (votação e ruído). As células rodadas a partir de 24/10/2026 guardam no "
            "próprio JSON a instrução literal (`instrucao`) e o primeiro prompt inteiro enviado "
            "(`_prompt_exemplo`).", ""]
    for arq, nome in EXPERIMENTOS:
        caminho = os.path.join(AQUI, "dados", arq)
        if not os.path.exists(caminho):
            out += ["### %s" % nome, "", "_(ainda não rodou — `dados/%s`)_" % arq, ""]
            continue
        d = json.load(open(caminho, encoding="utf-8"))
        cond = d.get("condicao", {}) if isinstance(d, dict) else {}
        am = d.get("amostra", {}) if isinstance(d, dict) else {}
        out += ["### %s" % nome, "", "`dados/%s`%s" % (arq, (" — amostra: %s" % ", ".join(
            "%s=%s" % (k, v) for k, v in am.items())) if am else ""), "",
            "| modelo | prompt | vocab | texto | lote | rep | obras | literal? |",
            "|---|---|---|---|---|---|---|---|"]
        for c in celulas(d):
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                curto(c.get("modelo", "?")), c.get("prompt", "padrao"),
                c.get("vocab", cond.get("vocab", "")), c.get("texto", cond.get("texto", "")),
                c.get("lote", cond.get("lote", "")), c.get("rep", "r1"),
                c.get("obras_distintas", c.get("obras_enviadas", "")),
                "sim" if c.get("instrucao") else "reconstruído (Anexo B)"))
        out.append("")


def secao_perfil(out):
    """O comportamento de cada modelo, medido nas mesmas obras — base da calibração."""
    def achar(arq, **filtro):
        caminho = os.path.join(AQUI, "dados", arq)
        if not os.path.exists(caminho):
            return {}
        res = {}
        for c in celulas(json.load(open(caminho, encoding="utf-8"))):
            if all(str(c.get(k, "padrao" if k == "prompt" else "")) == str(v) for k, v in filtro.items()):
                res.setdefault(c["modelo"], c)
        return res

    def por_obra(c):
        n = c.get("obras_distintas") or c.get("obras_enviadas") or 0
        return len(c.get("_pares", [])) / n if n else None

    padrao = achar("q4_resumo.json")
    central = achar("q6_prompt_central.json")
    lote300 = achar("grade_contexto.json", lote=300)
    tudo = achar("cen_ontologia.json", vocab="tudo")
    controlada = achar("cen_ontologia.json", vocab="controlada")
    out += ["## Anexo D — Perfil de comportamento de cada modelo (medido)", "",
            "Mesmas obras para todo modelo. `c/obra` = pares (obra, conceito) por obra distinta; "
            "`vazias` = obras devolvidas sem conceito; `%ctr` = conceitos que são do vocabulário "
            "controlado. Rótulos sem normalização — a tabela do Q6 nas notas normaliza caixa, acento "
            "e plural, por isso os números lá diferem um pouco. Ver `PERFIS.md` para a leitura e a "
            "instrução que compensa cada desvio.", "",
            "| modelo | c/obra padrão | c/obra central | vazias padrão | %ctr padrão | "
            "cobertura lote 300 | cobertura ontologia controlada | cobertura vocabulário inteiro |",
            "|---|---|---|---|---|---|---|---|"]
    for m in MODELOS:
        p, ce = padrao.get(m, {}), central.get(m, {})
        def f(c, chave, casas=2):
            return num(c[chave], casas) if c.get(chave) is not None else "—"
        out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            curto(m),
            num(por_obra(p)) if p else "—", num(por_obra(ce)) if ce else "—",
            num(1 - p["cobertura"]) if p else "—",
            num(p["pct_controlado"]) if p else "—",
            f(lote300.get(m, {}), "cobertura"), f(controlada.get(m, {}), "cobertura"),
            f(tudo.get(m, {}), "cobertura")))
    out.append("")


def secao_precos(out):
    out += ["## Anexo E — Preços usados no custo (US$ por 1M tokens)", "",
            "| modelo | entrada | saída (inclui raciocínio) | fonte |", "|---|---|---|---|"]
    for m, (e, s, fonte) in PRECOS.items():
        out.append("| %s | %s | %s | %s |" % (curto(m), num(e), num(s), fonte))
    out.append("")


def main():
    out = ["# Anexos — modelos mais fracos no KOA", "",
           "_Gerado por `gerar_anexos.py` a partir de `prompts/` e `dados/`. Não editar à mão._", ""]
    secao_parametros(out)
    secao_prompts(out)
    secao_prompt_por_modelo(out)
    secao_perfil(out)
    secao_precos(out)
    with open(os.path.join(AQUI, "ANEXOS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("ANEXOS.md:", len(out), "linhas")


if __name__ == "__main__":
    main()
