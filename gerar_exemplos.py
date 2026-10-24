# -*- coding: utf-8 -*-
"""Gera EXEMPLOS.md: casos concretos, bons e ruins, tirados dos dados.

Cada caso é escolhido por REGRA (abaixo), não à mão, para o leitor poder conferir
que não é escolha conveniente; a seleção é determinística (empates pelo uid).

  A. lado a lado      mesma obra, os 5 modelos, e as palavras-chave do autor
  B. obra vazia       o lite devolve nada; o forte acerta palavra do autor
  C. prompt conserta  vazia com o padrão, preenchida com «central»
  D. copia a lista    conceito que só aparece com a ontologia inteira e não está no texto
  E. excesso          a obra com mais conceitos do modelo que mais fala
  F. documento longo  o que cada modelo tira da tese conforme o tamanho
  G. erro de sentido  a proposta sobre tuning de banco de dados

    python3 gerar_exemplos.py
"""
from __future__ import annotations

import json
import os
import re
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
ORDEM = ["gemini-2.5-flash-lite", "gemini-2.5-flash", "gemini-3.5-flash",
         "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]


def carregar(arq):
    c = os.path.join(AQUI, "dados", arq)
    return json.load(open(c, encoding="utf-8")) if os.path.exists(c) else None


def cels(d):
    return (d.get("celulas") or d.get("resultados") or []) if d else []


def por_obra(c):
    out = {}
    for p in c.get("_pares", []):
        u, _, k = p.partition("|")
        out.setdefault(u, []).append(k.replace("_", " "))
    return {u: sorted(set(v)) for u, v in out.items()}


def toks(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return {t.rstrip("s") for t in re.findall(r"[a-z]{4,}", s)}


def bate(conceitos, kws):
    """Heurística de seleção (sem embedding): palavra de conteúdo em comum."""
    tk = set().union(*(toks(k) for k in kws)) if kws else set()
    return [c for c in conceitos if toks(c) & tk]


def curto(m):
    return m.replace("gemini-", "")


def lista(xs):
    return ", ".join(xs) if xs else "**(vazio)**"


def resumo(info, n=300):
    r = (info.get("resumo") or "").strip()
    return (r[:n] + "…") if len(r) > n else (r or "_(sem resumo)_")


def obra_md(uid, info):
    return ["**«%s»** — %s" % (info["titulo"], ", ".join(info.get("professores", [])[:2])), "",
            "> %s" % resumo(info), "",
            "Palavras-chave do autor: %s" % (", ".join(info["kw_autor"]) or "_(nenhuma)_"), ""]


def main():
    info = carregar("obras_info.json") or {}
    out = ["# Exemplos — casos bons e ruins", "",
           "_Gerado por `gerar_exemplos.py`. Cada caso é escolhido por regra fixa (descrita "
           "em cada seção), sobre os dados de `dados/`; não há escolha à mão._", "",
           "Os conceitos são os que o modelo devolveu, em inglês, antes do mapeamento ao "
           "vocabulário. As palavras-chave do autor vêm do Lattes e não são vistas pelo modelo.", ""]

    q4 = {c["modelo"]: por_obra(c) for c in cels(carregar("q4_resumo.json"))}
    q6 = {c["modelo"]: por_obra(c) for c in cels(carregar("q6_prompt_central.json"))}
    # Obras da amostra Q4 (inclusive as que algum modelo devolveu vazias) com gabarito.
    tam = next((c.get("_tam") for c in cels(carregar("q6_prompt_central.json")) if c.get("_tam")), {})
    amostra_q4 = sorted(u for u in (set(tam) or {u for m in q4.values() for u in m})
                        if u in info and info[u]["kw_autor"])

    # A. lado a lado: a obra com gabarito em que os modelos MAIS divergem (nº de conceitos
    # distintos na união ÷ média por modelo), e a em que mais concordam.
    def divergencia(u):
        conjs = [set(q4[m].get(u, [])) for m in ORDEM if m in q4]
        uni = set().union(*conjs)
        media = sum(len(c) for c in conjs) / max(1, len(conjs))
        return len(uni) / max(0.5, media)
    if amostra_q4:
        ordenadas = sorted(amostra_q4, key=lambda u: (divergencia(u), u))
        out += ["## A. A mesma obra, cinco modelos (prompt padrão)", "",
                "Regra: entre as obras da amostra Q4 com palavras-chave do autor, a de **maior** "
                "e a de **menor** divergência entre modelos (conceitos distintos na união ÷ "
                "média por modelo).", ""]
        for rot, u in (("Maior divergência", ordenadas[-1]), ("Menor divergência", ordenadas[0])):
            out += ["### %s" % rot, ""] + obra_md(u, info[u])
            out += ["| modelo | conceitos | batem com o autor |", "|---|---|---|"]
            for m in ORDEM:
                if m in q4:
                    cs = q4[m].get(u, [])
                    out.append("| %s | %s | %s |" % (curto(m), lista(cs), ", ".join(bate(cs, info[u]["kw_autor"])) or "—"))
            out.append("")

    # B/C. vazia no lite com o padrão; o forte acerta; e o «central» conserta?
    for lite in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"):
        if lite not in q4:
            continue
        casos = [u for u in amostra_q4 if not q4[lite].get(u)
                 and bate(q4.get("gemini-2.5-flash-lite", {}).get(u, []), info[u]["kw_autor"])]
        consertou = [u for u in casos if q6.get(lite, {}).get(u)]
        out += ["## B/C. %s devolve a obra vazia" % curto(lite), "",
                "Regra: obras da amostra Q4 que o %s devolveu **sem conceito** com o prompt "
                "padrão, enquanto o 2.5-flash-lite acertou palavra do autor: **%d** obras. Com o "
                "prompt «central», **%d** delas passam a ter conceito. Mostra-se a primeira de "
                "cada (por uid)." % (curto(lite), len(casos), len(consertou)), ""]
        if consertou:
            u = consertou[0]
            out += obra_md(u, info[u]) + [
                "| | conceitos |", "|---|---|",
                "| 2.5-flash-lite, padrão | %s |" % lista(q4["gemini-2.5-flash-lite"].get(u, [])),
                "| %s, padrão | %s |" % (curto(lite), lista(q4[lite].get(u, []))),
                "| %s, **central** | %s |" % (curto(lite), lista(q6[lite].get(u, []))), ""]
        sem_conserto = [u for u in casos if u not in consertou]
        if sem_conserto:
            u = sem_conserto[0]
            out += ["Caso que o «central» **não** conserta:", ""] + obra_md(u, info[u]) + [
                "| | conceitos |", "|---|---|",
                "| 2.5-flash-lite, padrão | %s |" % lista(q4["gemini-2.5-flash-lite"].get(u, [])),
                "| %s, central | %s |" % (curto(lite), lista(q6.get(lite, {}).get(u, []))), ""]

    # D. copia a lista: conceito que só aparece com a ontologia controlada inteira e que
    # não tem nenhuma palavra no título+resumo.
    onto = {(c["modelo"], c["vocab"]): por_obra(c) for c in cels(carregar("cen_ontologia.json"))}
    m = "gemini-2.5-flash-lite"
    if (m, "controlada") in onto and (m, "emb30") in onto:
        achados = []
        for u in sorted(onto[(m, "controlada")]):
            if u not in info:
                continue
            texto = toks(info[u]["titulo"] + " " + info[u].get("resumo", ""))
            so_lista = [c for c in onto[(m, "controlada")][u]
                        if c not in onto[(m, "emb30")].get(u, []) and not (toks(c) & texto)]
            if len(so_lista) >= 2:
                achados.append((len(so_lista), u, so_lista))
        achados.sort(key=lambda x: (-x[0], x[1]))
        out += ["## D. Copiar da lista em vez de ler o texto (2.5-flash-lite)", "",
                "Regra: na amostra Q4, conceitos que o 2.5-flash-lite devolveu **só** quando "
                "recebeu a ontologia controlada inteira (15 mil rótulos) e que **não têm nenhuma "
                "palavra** no título nem no resumo. %d obras têm ≥ 2 desses; mostra-se a com mais."
                % len(achados), ""]
        if achados:
            _, u, so_lista = achados[0]
            out += obra_md(u, info[u]) + [
                "| vocabulário no prompt | conceitos |", "|---|---|",
                "| 30 candidatos (`emb30`) | %s |" % lista(onto[(m, "emb30")].get(u, [])),
                "| ontologia inteira (`controlada`) | %s |" % lista(onto[(m, "controlada")][u]),
                "", "Só com a lista inteira, e sem apoio no texto: **%s**." % ", ".join(so_lista), ""]

    # E. excesso: a obra com mais conceitos do 2.5-flash (o que mais fala).
    if "gemini-2.5-flash" in q4:
        u = max(sorted(amostra_q4), key=lambda x: len(q4["gemini-2.5-flash"].get(x, [])))
        cs = q4["gemini-2.5-flash"][u]
        out += ["## E. Excesso (2.5-flash)", "",
                "Regra: a obra da amostra Q4 com mais conceitos do 2.5-flash.", ""] + obra_md(u, info[u]) + [
                "| modelo | nº | conceitos |", "|---|---|---|"]
        for mm in ("gemini-2.5-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"):
            c2 = q4.get(mm, {}).get(u, [])
            out.append("| %s | %d | %s |" % (curto(mm), len(c2), lista(c2)))
        out.append("")

    # F/G. documentos longos: conceitos por tamanho de texto.
    for arq, titulo, regra in (
            ("cen_tese.json", "F. Documento longo: a tese de Seabra (2026)",
             "Conceitos devolvidos para a tese inteira e para cortes dela, por modelo."),
            ("cen_proposta.json", "G. Documento longo: proposta de tese sobre tuning de banco de dados",
             "Conceitos devolvidos para a proposta, por modelo e tamanho. Procurar «fine tuning»: "
             "o tema é ajuste (tuning) de banco de dados, não ajuste fino de modelo.")):
        d = carregar(arq)
        if not d:
            continue
        out += ["## %s" % titulo, "", regra, "",
                "| modelo | vocab | texto (caracteres) | nº | conceitos |", "|---|---|---|---|---|"]
        for c in sorted(cels(d), key=lambda c: (ORDEM.index(c["modelo"]), c.get("vocab", ""))):
            cs = sorted({p.partition("|")[2].replace("_", " ") for p in c.get("_pares", [])})
            out.append("| %s | %s | %s | %d | %s |" % (curto(c["modelo"]), c.get("vocab"),
                                                     c.get("texto", "").replace("resumo:", ""), len(cs), lista(cs)))
        out.append("")

    with open(os.path.join(AQUI, "EXEMPLOS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("EXEMPLOS.md:", len(out), "linhas")


if __name__ == "__main__":
    main()
