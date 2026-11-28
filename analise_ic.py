# -*- coding: utf-8 -*-
"""Intervalos de confiança e comparações pareadas, sem nenhuma chamada de geração.

Tudo sai das saídas guardadas:

  dados/por_obra/*.json            acerto obra a obra de cada célula do QuemPUC
                                   (gabarito_autores.py avaliar --por-obra, no contêiner)
  dados/e2e_*.json                 respostas da busca, pergunta a pergunta, por KB
  bndes/dados/analise_fase2.json   F1 por contrato de cada execução do BNDES

Métodos (fixos aqui, antes de olhar os resultados):
  * taxa de acerto de UMA célula: intervalo de Wilson de 95%;
  * diferença entre duas células sobre as MESMAS obras, perguntas ou contratos:
    bootstrap pareado por percentil, 10.000 reamostragens, semente fixa;
  * duas taxas sobre as mesmas obras: também o teste exato de McNemar (bilateral).

    python3 analise_ic.py            # escreve ICS.md e dados/ics.json
"""
from __future__ import annotations

import json
import math
import os
import random
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
B, SEMENTE = 10000, 20261127

# Configuração calibrada de cada modelo no QuemPUC (Tabela 2 do artigo): (prompt, vocabulário).
# Onde o artigo dá uma faixa (3.5-flash-lite na Psicologia), entram as duas células.
CALIBRADA = {
    "gemini-2.5-flash-lite": ("separado+idcurto+lote5", "emb30"),
    "gemini-2.5-flash": ("padrao+lote5", "emb30"),
    "gemini-3.5-flash": ("padrao+lote5", "emb30"),
    "gemini-3.1-flash-lite": ("central", "nenhum"),
    "gemini-3.5-flash-lite": ("literal", "nenhum"),
    "gemma-4-26b-a4b-it": ("separado+idcurto+lote5+pensar:minimal", "emb30"),
    "gemma-4-31b-it": ("padrao", "emb30"),
    "gemma4:e4b": ("padrao+idcurto+pensar:minimal", "emb30"),
    "gemma3:4b": ("separado+idcurto+lote5", "emb30"),
    "llama3.2:3b": ("padrao+lote5", "emb30"),
    "qwen2.5:3b-instruct-q8_0": ("literal", "emb30"),
}
# O padrão de produção; para os Gemma, o padrão roda com o raciocínio no mínimo
# (é como o extrator os chama), e o Gemma 31b é a exceção: seu padrão já é o calibrado.
PADRAO = {m: ("padrao", "emb30") for m in CALIBRADA}
PADRAO["gemma-4-26b-a4b-it"] = ("padrao+pensar:minimal", "emb30")
PADRAO["gemma4:e4b"] = ("padrao+pensar:minimal", "emb30")
PRODUCAO = "gemini-2.5-flash-lite"

BNDES_CALIBRADA = {  # Tabela 4 (seleção pela métrica por item, v2)
    "gemini-25-flash-lite": ("default", "chunk12k+temp02"),
    "gemini-25-flash": ("default", "chunk12k+temp02"),
    "gemini-31-flash-lite": ("default", "default"),
    "gemini-35-flash-lite": ("default", "chunk12k+temp02"),
    "gemini-35-flash": ("default", "chunk12k"),
    "gemini-36-flash": ("default", "chunk12k"),
    "gemma-4-31b-it": ("base", "base"),
    "gemma-4-26b-a4b-it": ("base", "base"),
    "gemma4-e4b": ("base", "think"),
    "qwen25-3b-instruct-q8_0": ("base", "indep"),
}
E2E = [  # (rótulo, arquivo, índice da rodada)
    ("production x production (search noise)", "e2e_prod.json", 1),
    ("control: 2.5-flash-lite, default", "e2e_25lite_padrao.json", 0),
    ("2.5-flash-lite, top3", "e2e_25lite_top3.json", 0),
    ("3.1-flash-lite, central, no list", "e2e_31lite_central_nenhum.json", 0),
    ("gemma4:e4b local, default + short ids", "e2e_gemma4e4b.json", 0),
]


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if not n:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def boot_media(v: list[float], rng: random.Random) -> tuple[float, float]:
    n = len(v)
    m = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return (m[int(0.025 * B)], m[int(0.975 * B) - 1])


def boot_dif(a: list[float], b: list[float], rng: random.Random) -> tuple[float, float]:
    """IC de média(a) − média(b), reamostrando os MESMOS índices nos dois (pareado)."""
    return boot_media([x - y for x, y in zip(a, b)], rng)


def mcnemar(a: list[int], b: list[int]) -> float:
    """p bilateral exato (binomial) sobre os pares discordantes."""
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    n01 = sum(1 for x, y in zip(a, b) if y and not x)
    n, k = n10 + n01, min(n10, n01)
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def f2(x: float) -> str:
    return f"{x:.2f}"


def ic(par: tuple[float, float]) -> str:
    return f"[{par[0]:.2f}, {par[1]:.2f}]"


def sinal(x: float) -> str:
    return f"{x:+.2f}"


# ───────────────────────────── QuemPUC ─────────────────────────────

def carregar_por_obra(*arquivos: str) -> dict:
    cel = {}
    for arq in arquivos:
        caminho = os.path.join(AQUI, "dados", "por_obra", arq)
        if not os.path.exists(caminho):
            continue
        for c in json.load(open(caminho, encoding="utf-8")):
            chave = (c["modelo"], c["prompt"], c["vocab"], str(c["lote"]), c.get("rep", "r1"))
            cel[chave] = c
    return cel


def achar(cel: dict, modelo: str, cfg: tuple[str, str]):
    for (m, p, v, _l, r), c in cel.items():
        if m == modelo and p == cfg[0] and v == cfg[1] and r == "r1":
            return c
    return None


def quempuc_amostra(nome: str, cel: dict, rng: random.Random, saida: dict, linhas: list[str]) -> None:
    ref = achar(cel, PRODUCAO, CALIBRADA[PRODUCAO])
    linhas += [f"\n### {nome}\n",
               "| modelo | configuração | n | acerto [IC 95%] | precisão | conceitos/obra | "
               "padrão | ganho sobre o padrão [IC] | p (McNemar) | dif. para a produção calibrada [IC] |",
               "|---|---|---|---|---|---|---|---|---|---|"]
    reg = saida.setdefault(nome, {})
    for modelo, cfg in CALIBRADA.items():
        c = achar(cel, modelo, cfg)
        if not c:
            continue
        uids = sorted(c["obras"])
        acertos = [c["obras"][u][0] for u in uids]
        k, n = sum(acertos), len(uids)
        w = wilson(k, n)
        nconc = sum(c["obras"][u][1] for u in uids)
        nbate = sum(c["obras"][u][2] for u in uids)
        item = {"config": "+".join(cfg), "n": n, "acerto": k / n, "ic": w,
                "precisao": nbate / max(1, nconc), "conceitos_por_obra": nconc / n}
        pad_txt = ganho_txt = p_txt = "—"
        d = achar(cel, modelo, PADRAO[modelo])
        if d and PADRAO[modelo] != cfg:
            pa = [d["obras"].get(u, [0])[0] for u in uids]
            dif = boot_dif([float(x) for x in acertos], [float(x) for x in pa], rng)
            p = mcnemar(acertos, pa)
            item.update(padrao=sum(pa) / n, ganho=(k - sum(pa)) / n, ganho_ic=dif, ganho_p=p)
            pad_txt, ganho_txt, p_txt = f2(sum(pa) / n), f"{sinal((k - sum(pa)) / n)} {ic(dif)}", f"{p:.3f}"
        ref_txt = "—"
        if ref and modelo != PRODUCAO:
            ra = [ref["obras"].get(u, [0])[0] for u in uids]
            dif = boot_dif([float(x) for x in acertos], [float(x) for x in ra], rng)
            item.update(dif_producao=(k - sum(ra)) / n, dif_producao_ic=dif, dif_producao_p=mcnemar(acertos, ra))
            ref_txt = f"{sinal((k - sum(ra)) / n)} {ic(dif)}"
        reg[modelo] = item
        linhas.append(f"| {modelo} | {'+'.join(cfg)} | {n} | {f2(k / n)} {ic(w)} | {f2(item['precisao'])} | "
                      f"{item['conceitos_por_obra']:.1f} | {pad_txt} | {ganho_txt} | {p_txt} | {ref_txt} |")


def prompt_unico(cel: dict, cel_val: dict, saida: dict, linhas: list[str]) -> None:
    """Uma configuração só para todos × uma por modelo, na amostra de ajuste (98 obras),
    e o que as duas dão na validação quando a célula existe lá."""
    por_cfg = defaultdict(dict)
    for (m, p, v, _l, r), c in cel.items():
        if r != "r1" or m not in CALIBRADA:
            continue
        obras = c["obras"]
        por_cfg[(p, v)][m] = sum(x[0] for x in obras.values()) / max(1, len(obras))
    modelos = [m for m in CALIBRADA if any(m in d for d in por_cfg.values())]
    linhas += ["\n### Uma configuração para todos × uma por modelo (amostra de ajuste)\n",
               "Só entram configurações rodadas em TODOS os modelos da comparação. "
               "«por modelo» é a calibrada da Tabela 2; os Gemma rodam com o raciocínio que o extrator usa.\n"]
    reg = saida.setdefault("prompt_unico", {})
    for nome_g, grupo in (("API Gemini (5)", [m for m in modelos if m.startswith("gemini")]),
                          ("todos os calibráveis", modelos)):
        # um modelo pode ter a mesma instrução com e sem o sufixo de raciocínio
        def taxa(cfg, m):
            for suf in ("", "+pensar:minimal"):
                t = por_cfg.get((cfg[0] + suf, cfg[1]), {}).get(m)
                if t is not None:
                    return t
            return None
        bases = sorted({(p.replace("+pensar:minimal", ""), v) for (p, v) in por_cfg})
        comuns = [c for c in bases if all(taxa(c, m) is not None for m in grupo)]
        if not comuns or not grupo:
            continue
        medias = sorted(((sum(taxa(c, m) for m in grupo) / len(grupo), c) for c in comuns), reverse=True)
        calib = [achar(cel, m, CALIBRADA[m]) for m in grupo]
        por_modelo = sum(sum(x[0] for x in c["obras"].values()) / len(c["obras"]) for c in calib if c) / len(grupo)
        padrao = sum(taxa(("padrao", "emb30"), m) or 0 for m in grupo) / len(grupo)
        melhor = medias[0]
        pior_no_melhor = min(taxa(melhor[1], m) for m in grupo)
        reg[nome_g] = {"modelos": grupo, "configs_comuns": len(comuns), "padrao": padrao,
                       "melhor_unica": {"config": "+".join(melhor[1]), "media": melhor[0], "minimo": pior_no_melhor},
                       "por_modelo": por_modelo,
                       "ranking": [{"config": "+".join(c), "media": m,
                                    "min": min(taxa(c, x) for x in grupo),
                                    "max": max(taxa(c, x) for x in grupo)} for m, c in medias]}
        linhas += [f"**{nome_g}** — {len(grupo)} modelos, {len(comuns)} configurações comuns. "
                   f"Padrão de produção: média {f2(padrao)}. Melhor configuração única: "
                   f"`{'+'.join(melhor[1])}`, média {f2(melhor[0])} (pior modelo {f2(pior_no_melhor)}). "
                   f"Uma por modelo: média {f2(por_modelo)}.\n",
                   "| configuração única | média | pior modelo | melhor modelo |", "|---|---|---|---|"]
        linhas += [f"| `{'+'.join(c)}` | {f2(m)} | {f2(min(taxa(c, x) for x in grupo))} | "
                   f"{f2(max(taxa(c, x) for x in grupo))} |" for m, c in medias]
        # a mesma comparação na validação, se a configuração única foi rodada lá para todos
        if cel_val:
            ok = [achar(cel_val, m, melhor[1]) or achar(cel_val, m, (melhor[1][0] + "+pensar:minimal", melhor[1][1]))
                  for m in grupo]
            if all(ok):
                u = sum(sum(x[0] for x in c["obras"].values()) / len(c["obras"]) for c in ok) / len(grupo)
                pm = sum(sum(x[0] for x in achar(cel_val, m, CALIBRADA[m])["obras"].values()) /
                         len(achar(cel_val, m, CALIBRADA[m])["obras"]) for m in grupo) / len(grupo)
                reg[nome_g]["validacao"] = {"unica": u, "por_modelo": pm}
                linhas.append(f"\nNa validação: configuração única {f2(u)}, uma por modelo {f2(pm)}.\n")
            else:
                faltam = [m for m, c in zip(grupo, ok) if not c]
                reg[nome_g]["validacao"] = None
                linhas.append(f"\nNa validação a configuração única não foi rodada para: {', '.join(faltam)}.\n")
        linhas.append("")


UNICA = ("separado+idcurto+lote5", "emb30")   # a melhor configuração única na amostra de ajuste


def unica_por_modelo(cel: dict, rng: random.Random, saida: dict, linhas: list[str]) -> None:
    """Modelo a modelo: a configuração única × a calibrada, pareadas nas mesmas obras."""
    linhas += ["\n### A configuração única × a calibrada, modelo a modelo (amostra de ajuste)\n",
               f"Configuração única: `{'+'.join(UNICA)}` (nos Gemma, com o raciocínio no mínimo).\n",
               "| modelo | única | calibrada | calibrada − única [IC] |", "|---|---|---|---|"]
    reg = saida.setdefault("unica_por_modelo", {})
    for modelo, cfg in CALIBRADA.items():
        a = achar(cel, modelo, UNICA) or achar(cel, modelo, (UNICA[0] + "+pensar:minimal", UNICA[1]))
        b = achar(cel, modelo, cfg)
        if not a or not b:
            continue
        uids = sorted(b["obras"])
        va = [float(a["obras"].get(u, [0])[0]) for u in uids]
        vb = [float(b["obras"][u][0]) for u in uids]
        d = boot_dif(vb, va, rng)
        reg[modelo] = {"unica": sum(va) / len(uids), "calibrada": sum(vb) / len(uids),
                       "dif": (sum(vb) - sum(va)) / len(uids), "ic": d}
        linhas.append(f"| {modelo} | {f2(sum(va) / len(uids))} | {f2(sum(vb) / len(uids))} | "
                      f"{sinal((sum(vb) - sum(va)) / len(uids))} {ic(d)} |")


# ───────────────────────────── busca ─────────────────────────────

def jac(a, b) -> float:
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a | b) else 1.0


def busca(rng: random.Random, saida: dict, linhas: list[str]) -> None:
    ref = {r["id"]: r for r in json.load(open(os.path.join(AQUI, "dados", "e2e_prod.json")))["rodadas"][0]["respostas"]}
    ids = sorted(ref)
    por = {}
    for rot, arq, i in E2E:
        resp = {r["id"]: r for r in json.load(open(os.path.join(AQUI, "dados", arq)))["rodadas"][i]["respostas"]}
        por[rot] = {
            "intent": [float(resp[q]["intent"] == ref[q]["intent"]) for q in ids],
            "atoms": [jac(resp[q]["atoms"], ref[q]["atoms"]) for q in ids],
            "top3": [jac(resp[q]["top"], ref[q]["top"]) for q in ids],
        }
    controle = E2E[1][0]
    linhas += ["\n## Busca de ponta a ponta (34 perguntas; concordância com a busca sobre a KB de produção)\n",
               "| KB | intenção [IC] | conceitos ancorados [IC] | 3 primeiros [IC] | "
               "dif. para o controle: conceitos [IC] | dif. para o controle: 3 primeiros [IC] |",
               "|---|---|---|---|---|---|"]
    reg = saida.setdefault("busca", {})
    for rot, _a, _i in E2E:
        v = por[rot]
        item = {k: {"media": sum(x) / len(x), "ic": boot_media(x, rng)} for k, x in v.items()}
        d_at = d_top = "—"
        if rot not in (E2E[0][0], controle):
            da, dt = boot_dif(v["atoms"], por[controle]["atoms"], rng), boot_dif(v["top3"], por[controle]["top3"], rng)
            ma = sum(v["atoms"]) / len(ids) - sum(por[controle]["atoms"]) / len(ids)
            mt = sum(v["top3"]) / len(ids) - sum(por[controle]["top3"]) / len(ids)
            item.update(dif_atoms=ma, dif_atoms_ic=da, dif_top3=mt, dif_top3_ic=dt)
            d_at, d_top = f"{sinal(ma)} {ic(da)}", f"{sinal(mt)} {ic(dt)}"
        reg[rot] = item
        linhas.append(f"| {rot} | {f2(item['intent']['media'])} {ic(item['intent']['ic'])} | "
                      f"{f2(item['atoms']['media'])} {ic(item['atoms']['ic'])} | "
                      f"{f2(item['top3']['media'])} {ic(item['top3']['ic'])} | {d_at} | {d_top} |")


# ───────────────────────────── BNDES ─────────────────────────────

def bndes(rng: random.Random, saida: dict, linhas: list[str]) -> None:
    g = json.load(open(os.path.join(AQUI, "bndes", "dados", "analise_fase2.json")))["groups"]

    def f1(modelo, cfg, amostra):
        ex = g.get(f"nb3|{modelo}|{cfg}|{amostra}")
        if not ex:
            return None
        return {c["item"]: (c.get("primary_v2") or 0.0) if c.get("covered") else 0.0 for c in ex[0]["per_contract"]}

    linhas += ["\n## BNDES, Semantic Onboarding (F1 por item; 10 contratos de validação)\n",
               "| modelo | padrão → calibrada | F1 padrão [IC] | F1 calibrada [IC] | ganho [IC] |", "|---|---|---|---|---|"]
    reg = saida.setdefault("bndes", {})
    for modelo, (pad, cal) in BNDES_CALIBRADA.items():
        a, b = f1(modelo, pad, "validation10"), f1(modelo, cal, "validation10")
        if not a or not b:
            continue
        itens = sorted(a)
        va, vb = [a[i] for i in itens], [b.get(i, 0.0) for i in itens]
        item = {"padrao": pad, "calibrada": cal, "n": len(itens),
                "f1_padrao": sum(va) / len(va), "f1_padrao_ic": boot_media(va, rng),
                "f1_calibrada": sum(vb) / len(vb), "f1_calibrada_ic": boot_media(vb, rng)}
        ganho = "—"
        if pad != cal:
            d = boot_dif(vb, va, rng)
            item.update(ganho=item["f1_calibrada"] - item["f1_padrao"], ganho_ic=d,
                        contratos_melhores=sum(1 for x, y in zip(vb, va) if x > y))
            ganho = f"{sinal(item['ganho'])} {ic(d)} ({item['contratos_melhores']}/{len(itens)} contratos)"
        reg[modelo] = item
        linhas.append(f"| {modelo} | {pad} → {cal} | {f2(item['f1_padrao'])} {ic(item['f1_padrao_ic'])} | "
                      f"{f2(item['f1_calibrada'])} {ic(item['f1_calibrada_ic'])} | {ganho} |")
    # comparações entre modelos, sobre os mesmos contratos
    for chave, rot, (m1, c1), (m2, c2) in (
            ("35lite_menos_35flash", "3.5-flash-lite calibrado − 3.5-flash calibrado",
             ("gemini-35-flash-lite", "chunk12k+temp02"), ("gemini-35-flash", "chunk12k")),
            ("35lite_menos_base", "3.5-flash-lite calibrado − 2.5-flash-lite padrão (linha de base)",
             ("gemini-35-flash-lite", "chunk12k+temp02"), ("gemini-25-flash-lite", "default")),
            ("local_menos_base", "gemma4:e4b local calibrado − 2.5-flash-lite padrão (linha de base)",
             ("gemma4-e4b", "think"), ("gemini-25-flash-lite", "default"))):
        a, b = f1(m1, c1, "validation10"), f1(m2, c2, "validation10")
        if a and b:
            itens = sorted(a)
            va, vb = [a[i] for i in itens], [b.get(i, 0.0) for i in itens]
            d = boot_dif(va, vb, rng)
            reg[chave] = {"dif": sum(va) / len(va) - sum(vb) / len(vb), "ic": d}
            linhas.append(f"\n{rot}: {sinal(sum(va) / len(va) - sum(vb) / len(vb))} {ic(d)}.")
    linhas.append("")


def validacao_grande(saida: dict, linhas: list[str]) -> None:
    """Validação maior (27/11/2026): 300 obras com palavra-chave, de 15 docentes de CC fora do ajuste e da validação.

    Só os três modelos Gemini lite foram rodados (a rodada parou por falta de rede na VM). Cada comparação usa
    um gerador novo com a mesma semente, para não depender da ordem das linhas.
    """
    caminho = os.path.join(AQUI, "dados", "por_obra", "po_cen_validar_grande.json")
    if not os.path.exists(caminho):
        return
    cel = {(c["modelo"].replace("gemini-", ""), c["prompt"], c["vocab"]): c["obras"] for c in json.load(open(caminho))}
    uids = sorted(next(iter(cel.values())))
    h = lambda k: [float(cel[k][u][0]) for u in uids]
    unica = ("separado+idcurto+lote5", "emb30")
    propria = {"2.5-flash-lite": unica, "3.1-flash-lite": ("central", "nenhum"), "3.5-flash-lite": ("literal", "nenhum"),
               "2.5-flash": ("padrao+lote5", "emb30"), "3.5-flash": ("padrao+lote5", "emb30")}
    reg = saida.setdefault("validacao_grande", {"obras": len(uids)})
    linhas += [f"\n## Validação maior (CC, {len(uids)} obras com palavra-chave, 15 docentes fora do ajuste e da validação)\n",
               "Cinco modelos Gemini (três lite, dois flash); quase todas as obras só têm título.\n",
               "| modelo | padrão [IC] | única [IC] | própria [IC] | única − padrão [IC] | própria − padrão [IC] | própria − única [IC] |",
               "|---|---|---|---|---|---|---|"]
    def taxa(x):
        return f"{f2(sum(x) / len(x))} {ic(wilson(int(sum(x)), len(x)))}"
    def dif(a, b):
        return f"{sinal(sum(a) / len(a) - sum(b) / len(b))} {ic(boot_dif(a, b, random.Random(SEMENTE)))}"
    for m, cfg in propria.items():
        p, u, o = h((m, "padrao", "emb30")), h((m,) + unica), h((m,) + cfg)
        reg[m] = {"padrao": sum(p) / len(p), "unica": sum(u) / len(u), "propria": sum(o) / len(o),
                  "propria_menos_unica_ic": boot_dif(o, u, random.Random(SEMENTE)),
                  "propria_menos_padrao_ic": boot_dif(o, p, random.Random(SEMENTE)),
                  "unica_menos_padrao_ic": boot_dif(u, p, random.Random(SEMENTE))}
        linhas.append(f"| {m} | {taxa(p)} | {taxa(u)} | {taxa(o)} | {dif(u, p)} | {dif(o, p)} | "
                      f"{'—' if cfg == unica else dif(o, u)} |")
    ref = h(("2.5-flash-lite",) + unica)
    linhas.append("\nCalibrado de cada modelo − calibrado da produção (2.5-flash-lite):")
    for m in ("3.1-flash-lite", "3.5-flash-lite", "2.5-flash", "3.5-flash"):
        o = h((m,) + propria[m])
        reg[m]["menos_producao_ic"] = boot_dif(o, ref, random.Random(SEMENTE))
        linhas.append(f"- {m}: {dif(o, ref)}")


def main() -> int:
    # uma semente por bloco: o resultado de um bloco não depende dos outros
    novo = lambda: random.Random(SEMENTE)
    saida: dict = {"metodo": {"bootstrap": B, "semente": SEMENTE, "ic": "95%",
                              "taxa": "Wilson", "diferenca": "bootstrap pareado por percentil"}}
    linhas = ["# Intervalos de confiança e comparações pareadas\n",
              f"Gerado por `analise_ic.py` a partir das saídas guardadas; nenhuma chamada de geração. "
              f"Taxa: Wilson 95%. Diferença: bootstrap pareado por percentil, {B} reamostragens, semente {SEMENTE}.\n",
              "## QuemPUC, acerto contra as palavras-chave do autor (limiar 0,75)"]
    val = carregar_por_obra("po_cen_validar.json", "po_cen_validar_local.json")
    psi = carregar_por_obra("po_cen_psicologia.json", "po_cen_psicologia_local.json")
    afi = carregar_por_obra("po_cen_afinar.json", "po_cen_local.json")
    if val:
        quempuc_amostra("Validação (CC, 32 obras com palavra-chave)", val, novo(), saida, linhas)
    if psi:
        quempuc_amostra("Psicologia (57 obras com palavra-chave)", psi, novo(), saida, linhas)
    if afi:
        quempuc_amostra("Ajuste (CC, 98 obras com palavra-chave)", afi, novo(), saida, linhas)
        prompt_unico(afi, val, saida, linhas)
        unica_por_modelo(afi, novo(), saida, linhas)
    validacao_grande(saida, linhas)
    busca(novo(), saida, linhas)
    bndes(novo(), saida, linhas)
    open(os.path.join(AQUI, "ICS.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    json.dump(saida, open(os.path.join(AQUI, "dados", "ics.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n".join(linhas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
