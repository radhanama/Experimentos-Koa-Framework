"""Builds the phase-2 results tables (markdown) from resultados/fase2/analise_fase2.json.

    KOA_BNDES_RESULTS=.../resultados/fase2 python3 -m koa.notebook_port.relatorio_fase2 > tabelas.md
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path
from statistics import mean

from koa.notebook_port import cli

ORDER = ["gemini-25-flash-lite", "gemini-25-flash", "gemini-31-flash-lite", "gemini-35-flash-lite", "gemini-35-flash",
         "gemini-36-flash", "gemma-4-31b-it", "gemma-4-26b-a4b-it", "gemma4-e4b", "qwen25-3b-instruct-q8_0",
         "llama32-3b", "gemma3-4b", "qwen25-05b"]
LABEL = {"gemini-25-flash-lite": "2.5-flash-lite (linha de base)", "gemini-25-flash": "2.5-flash",
         "gemini-31-flash-lite": "3.1-flash-lite", "gemini-35-flash-lite": "3.5-flash-lite", "gemini-35-flash": "3.5-flash",
         "gemini-36-flash": "3.6-flash", "gemma-4-31b-it": "gemma-4-31b (API)", "gemma-4-26b-a4b-it": "gemma-4-26b-a4b (API)",
         "gemma4-e4b": "gemma4:e4b (local)", "qwen25-3b-instruct-q8_0": "qwen2.5:3b (local)", "llama32-3b": "llama3.2:3b (local)",
         "gemma3-4b": "gemma3:4b (local)", "qwen25-05b": "qwen2.5:0.5b (local)"}


def f(x, n=2):
    return "—" if x is None else (f"{x:.{n}f}".replace(".", ","))


def load():
    return json.loads((cli.RESULTS / "analise_fase2.json").read_text(encoding="utf-8"))


def rows(groups, step, model, cfg, set_name):
    return groups.get("|".join([step, model, cfg, str(set_name)]), [])


def agg(rs, k):
    vals = [r[k] for r in rs if r.get(k) is not None]
    return mean(vals) if vals else None


def rng(rs, k):
    vals = [r[k] for r in rs if r.get(k) is not None]
    return (min(vals), max(vals)) if vals else (None, None)


def main_table(a) -> str:
    G, S = a["groups"], a["selection"]
    out = ["| modelo | config. escolhida | afinação: padrão (faixa de ruído) | afinação: escolhida | validação: padrão | "
           "validação: escolhida | núcleo fortes (val.) padrão → escolhida | cobertura (val.) | predicados da TBox (val.) | "
           "metadados F1 (val.) | US$/contrato | s/contrato |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in ORDER:
        s = S.get(m)
        if not s or "winner" not in s or s.get("winner") is None:
            continue
        base, win = s["base"], s["winner"]
        dt = rows(G, "nb3", m, base, "tuning10")
        wt = rows(G, "nb3", m, win, "tuning10")
        dv = rows(G, "nb3", m, base, "validation10")
        wv = rows(G, "nb3", m, win, "validation10") or dv
        lo, hi = rng(dt, "primary")
        cfgname = win + (" (inércia)" if s.get("inertia") else "")
        out.append(
            f"| {LABEL.get(m, m)} | {cfgname} | {f(agg(dt, 'primary'))} ({f(lo)}–{f(hi)}) | {f(agg(wt, 'primary'))} | "
            f"{f(agg(dv, 'primary'))} | {f(agg(wv, 'primary'))} | {f(agg(dv, 'core'))} → {f(agg(wv, 'core'))} | "
            f"{f(agg(wv, 'coverage'))} | {f(agg(wv, 'tbox'))} | {f(agg(wv, 'meta_f1'))} | "
            f"{f(agg(wv, 'usd'), 4) if 'gemini-36' not in m else 'n/v'} | {f(agg(wv, 'llm_s'), 0)} |")
    return "\n".join(out) + "\n"


def candidates_table(a) -> str:
    G, S = a["groups"], a["selection"]
    out = ["| modelo | configuração | rep. | primária (afinação) | cobertura | predicados da TBox | tokens de saída/contrato |",
           "|---|---|---|---|---|---|---|"]
    for m in ORDER:
        s = S.get(m)
        if not s or not s.get("candidates"):
            continue
        for c in s["candidates"]:
            mark = " **←**" if c["config"] == s.get("winner") else (" (vice)" if c["config"] == s.get("runner_up") else "")
            out.append(f"| {LABEL.get(m, m)} | {c['config']}{mark} | {c['reps']} | {f(c['primary'])} | {f(c['coverage'])} | "
                       f"{f(c['tbox'])} | {c['out_tok']:.0f} |")
    return "\n".join(out) + "\n"


def resemblance(a) -> str:
    G = a["groups"]
    out = ["| modelo (padrão) | conjunto | F1 específicos vs Antony (média; faixa) | metadados F1 | predicados da TBox | fatos/contrato |",
           "|---|---|---|---|---|---|"]
    for m in ["gemini-25-flash-lite", "gemini-36-flash"]:
        for st in ["tuning10", "validation10"]:
            rs = rows(G, "nb3", m, "default", st)
            if not rs:
                continue
            lo, hi = rng(rs, "primary")
            out.append(f"| {LABEL[m]} | {st} ({len(rs)} rep.) | {f(agg(rs, 'primary'))} ({f(lo)}–{f(hi)}) | {f(agg(rs, 'meta_f1'))} | "
                       f"{f(agg(rs, 'tbox'))} | {f(agg(rs, 'facts'), 0)} |")
    return "\n".join(out) + "\n"


def nb5_table(a) -> str:
    G = a["groups"]
    out = ["| modelo | válidas | recall conceitos | recall question frames | recall taxonomias | recall níveis | nº conceitos (ref. 8) | evidência literal | US$/execução |",
           "|---|---|---|---|---|---|---|---|---|"]
    for m in ORDER:
        rs = rows(G, "nb5", m, "default", None)
        if not rs:
            continue
        ok = [r for r in rs if r.get("valid")]
        out.append(f"| {LABEL.get(m, m)} | {len(ok)}/{len(rs)} | {f(agg(ok, 'concepts_r'))} | {f(agg(ok, 'frames_r'))} | "
                   f"{f(agg(ok, 'tax_r'))} | {f(agg(ok, 'levels_r'))} | {f(agg(ok, 'n_concepts'), 0)} | {f(agg(ok, 'grounded'))} | "
                   f"{f(agg(rs, 'usd'), 4) if 'gemini-36' not in m else 'n/v'} |")
    return "\n".join(out) + "\n"


def nb6_table(a) -> str:
    G = a["groups"]
    out = ["| modelo | estrutura exigida | critérios | question frames | falhou em |", "|---|---|---|---|---|"]
    for m in ORDER:
        rs = rows(G, "nb6", m, "default", None)
        for r in rs:
            out.append(f"| {LABEL.get(m, m)} | {'passa' if r.get('pass') else 'não passa'} | {r.get('criteria', '—')} | "
                       f"{r.get('qf', '—')} | {r.get('why') or '—'} |")
    return "\n".join(out) + "\n"


def spend() -> str:
    usd, unpriced, calls = 0.0, {}, 0
    for p in glob.glob(str(cli.RESULTS / "*" / "run.json")):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        model = d.get("client", {}).get("model", "")
        for v in d["items"].values():
            usd += v.get("usd", 0.0) or 0.0
            calls += v.get("calls", 0)
            if model not in cli.PRICES and d.get("client", {}).get("provider") == "gemini":
                t = unpriced.setdefault(model, [0, 0])
                t[0] += v.get("input_tokens", 0)
                t[1] += v.get("output_tokens", 0) + v.get("thinking_tokens", 0)
    lines = [f"Chamadas registradas: {calls}. Gasto com preço conhecido: **US$ {usd:.2f}**."]
    for m, (i, o) in unpriced.items():
        lines.append(f"Sem preço na tabela: {m} — {i/1e6:.2f} M tokens de entrada, {o/1e6:.2f} M de saída (US$ não verificado).")
    return "\n".join(lines) + "\n"


def main_table_v2(a) -> str:
    G, S = a["groups"], a["selection_v2"]
    out = ["| modelo | config. escolhida (v2) | afinação: padrão v2 (ruído) | afinação: escolhida | validação: padrão v2 | "
           "validação: escolhida v2 (P / R) | validação: vice | ancoragem (val., escolhida) | cópia do exemplo | cobertura | US$/contrato |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in ORDER:
        s = S.get(m)
        if not s or "base" not in s:
            continue
        base, win, run = s["base"], s.get("winner"), s.get("runner_up")
        dt, dv = rows(G, "nb3", m, base, "tuning10"), rows(G, "nb3", m, base, "validation10")
        wt = rows(G, "nb3", m, win, "tuning10") if win else []
        wv = (rows(G, "nb3", m, win, "validation10") if win else []) or dv
        rv = rows(G, "nb3", m, run, "validation10") if run else []
        lo, hi = rng(dt, "primary_v2")
        name = (win + (" (inércia)" if s.get("inertia") else "")) if win else "nenhuma (cobertura < 0,90)"
        out.append(f"| {LABEL.get(m, m)} | {name} | {f(agg(dt, 'primary_v2'))} ({f(lo)}–{f(hi)}) | "
                   f"{f(agg(wt, 'primary_v2')) if win else '—'} | {f(agg(dv, 'primary_v2'))} | "
                   f"{f(agg(wv, 'primary_v2'))} ({f(agg(wv, 'p_v2'))} / {f(agg(wv, 'r_v2'))}) | "
                   f"{(run + ' ' + f(agg(rv, 'primary_v2'))) if rv else '—'} | {f(agg(wv, 'anchored'))} | "
                   f"{f(agg(wv, 'copied'))} | {f(agg(wv, 'coverage'))} | "
                   f"{f(agg(wv, 'usd'), 4) if 'gemini-36' not in m else 'n/v'} |")
    return "\n".join(out) + "\n"


def v1_v2_table(a) -> str:
    G, S1, S2 = a["groups"], a["selection"], a["selection_v2"]
    out = ["| modelo | padrão afinação v1 | padrão afinação v2 | ancoragem padrão (af.) | cópia do exemplo (af.) | escolhida v1 | escolhida v2 |",
           "|---|---|---|---|---|---|---|"]
    for m in ORDER:
        s1, s2 = S1.get(m, {}), S2.get(m, {})
        if "base" not in s2:
            continue
        dt = rows(G, "nb3", m, s2["base"], "tuning10")
        out.append(f"| {LABEL.get(m, m)} | {f(agg(dt, 'primary'))} | {f(agg(dt, 'primary_v2'))} | {f(agg(dt, 'anchored'))} | "
                   f"{f(agg(dt, 'copied'))} | {s1.get('winner') or 'nenhuma'} | {s2.get('winner') or 'nenhuma'} |")
    return "\n".join(out) + "\n"


def exploratory_table(a) -> str:
    G, S2 = a["groups"], a["selection_v2"]
    out = ["| modelo | conjunto | config. | primária v2 (P / R) | primária v1 | ancoragem | cópia do exemplo | cobertura | predicados da TBox | s/contrato | US$/contrato |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in ["gemini-25-flash-lite", "gemma-4-26b-a4b-it", "gemma4-e4b", "qwen25-3b-instruct-q8_0"]:
        s = S2.get(m, {})
        base = s.get("base", "default")
        for st in ["tuning10", "validation10"]:
            cfgs = [base] + ([s["winner"]] if s.get("winner") and s.get("winner") != base else []) + ["excompact", "excompact+tboxcut"]
            for c in cfgs:
                rs = rows(G, "nb3", m, c, st)
                if not rs:
                    continue
                out.append(f"| {LABEL.get(m, m)} | {st} | {c} | {f(agg(rs, 'primary_v2'))} ({f(agg(rs, 'p_v2'))} / {f(agg(rs, 'r_v2'))}) | "
                           f"{f(agg(rs, 'primary'))} | {f(agg(rs, 'anchored'))} | {f(agg(rs, 'copied'))} | {f(agg(rs, 'coverage'))} | "
                           f"{f(agg(rs, 'tbox'))} | {f(agg(rs, 'llm_s'), 0)} | {f(agg(rs, 'usd'), 4)} |")
    return "\n".join(out) + "\n"


def main() -> int:
    a = load()
    print("## nb3 — padrão × calibrado (v2)\n\n" + main_table_v2(a))
    print("## v1 × v2\n\n" + v1_v2_table(a))
    print("## Exploratório excompact\n\n" + exploratory_table(a))
    print("## nb3 — padrão × calibrado (v1)\n\n" + main_table(a))
    print("## nb3 — todas as configurações na afinação\n\n" + candidates_table(a))
    print("## A referência se parece mais com qual modelo?\n\n" + resemblance(a))
    print("## nb5\n\n" + nb5_table(a))
    print("## nb6\n\n" + nb6_table(a))
    print("## Gasto\n\n" + spend())
    return 0


if __name__ == "__main__":
    sys.exit(main())
