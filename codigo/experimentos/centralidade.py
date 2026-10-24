"""Extrair menos é extrair pior? Mede se o modelo pega a IDEIA CENTRAL da obra.

Sem juiz. O «núcleo» de uma obra são os conceitos que pelo menos `--quorum` dos
OUTROS modelos da mesma condição extraíram (deixa-um-fora: o modelo avaliado não
vota no próprio gabarito). Rótulos normalizados (caixa, acento, plural, separador).

Por modelo:
  acerta_nucleo  obras com núcleo em que o modelo pegou ≥1 conceito do núcleo
  recall_nucleo  fração dos pares do núcleo que o modelo extraiu
  confirmados    fração dos pares DO MODELO que algum outro modelo também extraiu
  por_obra       conceitos por obra respondida (quanto ele «fala»)

Uso: python scripts/experimentos/centralidade.py docs/artigo-modelos-dados/q4_resumo.json
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import defaultdict


def norm(rotulo: str) -> str:
    t = unicodedata.normalize("NFKD", rotulo.lower()).encode("ascii", "ignore").decode()
    toks = [w for w in re.split(r"[^a-z0-9]+", t) if w]
    return "_".join(w[:-1] if len(w) > 3 and w.endswith("s") else w for w in toks)


def por_obra(pares: list[str]) -> dict[str, set[str]]:
    m: dict[str, set[str]] = defaultdict(set)
    for p in pares:
        uid, _, c = p.partition("|")
        m[uid].add(norm(c))
    return m


def medir(celulas: list[dict], quorum: int) -> list[dict]:
    mapas = {c["modelo"]: por_obra(c["_pares"]) for c in celulas}
    obras = set().union(*[set(m) for m in mapas.values()])
    linhas = []
    for modelo, meu in mapas.items():
        outros = [m for k, m in mapas.items() if k != modelo]
        com_nucleo = acertou = nucleo_tot = nucleo_meu = meus = conf = 0
        for uid in obras:
            votos: dict[str, int] = defaultdict(int)
            for m in outros:
                for c in m.get(uid, ()):
                    votos[c] += 1
            nucleo = {c for c, v in votos.items() if v >= quorum}
            mine = meu.get(uid, set())
            meus += len(mine)
            conf += sum(1 for c in mine if votos.get(c))
            if nucleo:
                com_nucleo += 1
                inter = len(mine & nucleo)
                acertou += inter > 0
                nucleo_tot += len(nucleo)
                nucleo_meu += inter
        linhas.append({
            "modelo": modelo,
            "obras_respondidas": sum(1 for u in meu if meu[u]),
            "por_obra": round(meus / max(1, sum(1 for u in meu if meu[u])), 2),
            "obras_com_nucleo": com_nucleo,
            "acerta_nucleo": round(acertou / max(1, com_nucleo), 3),
            "recall_nucleo": round(nucleo_meu / max(1, nucleo_tot), 3),
            "confirmados": round(conf / max(1, meus), 3),
        })
    return linhas


def contra_nucleo_fixo(celulas: list[dict], gabarito: list[dict], quorum: int) -> list[dict]:
    """Mesmas medidas, mas contra UM núcleo para todos (para comparar prompts).

    O núcleo vem das células `gabarito` (modelos fortes, prompt padrão); cada
    célula avaliada é medida contra ele, inclusive as do próprio gabarito — essas
    ficam favorecidas, e a comparação justa é a mesma célula com outro prompt.
    """
    votos: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for g in gabarito:
        for uid, cs in por_obra(g["_pares"]).items():
            for c in cs:
                votos[uid][c] += 1
    nucleo = {u: {c for c, v in vs.items() if v >= quorum} for u, vs in votos.items()}
    nucleo = {u: n for u, n in nucleo.items() if n}
    saida = []
    for cel in celulas:
        meu = por_obra(cel["_pares"])
        resp = [u for u in meu if meu[u]]
        meus = sum(len(meu[u]) for u in resp)
        conf = sum(1 for u in resp for c in meu[u] if votos.get(u, {}).get(c))
        acertou = sum(1 for u, n in nucleo.items() if meu.get(u, set()) & n)
        rec = sum(len(meu.get(u, set()) & n) for u, n in nucleo.items())
        saida.append({
            "modelo": "%s/%s" % (cel["modelo"], cel.get("prompt", "padrao")),
            "obras_respondidas": len(resp), "por_obra": round(meus / max(1, len(resp)), 2),
            "obras_com_nucleo": len(nucleo),
            "acerta_nucleo": round(acertou / max(1, len(nucleo)), 3),
            "recall_nucleo": round(rec / max(1, sum(len(n) for n in nucleo.values())), 3),
            "confirmados": round(conf / max(1, meus), 3),
        })
    return saida


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivos", nargs="+")
    ap.add_argument("--quorum", type=int, default=2)
    ap.add_argument("--vocab", default="emb30")
    ap.add_argument("--lote", type=int)
    ap.add_argument("--gabarito", help="modelos (vírgula) do 1º arquivo que formam um núcleo FIXO; "
                    "aí todas as células de todos os arquivos são medidas contra ele")
    a = ap.parse_args()
    if a.gabarito:
        fortes = set(a.gabarito.split(","))
        todas = []
        for f in a.arquivos:
            d = json.load(open(f))
            todas += [c for c in (d.get("celulas") or d.get("resultados")) if c.get("vocab") == a.vocab]
        d0 = json.load(open(a.arquivos[0]))
        gab = [c for c in (d0.get("celulas") or d0.get("resultados")) if c["modelo"] in fortes]
        print(f"núcleo fixo = ≥{a.quorum} de {sorted(fortes)}")
        print(f"{'modelo/prompt':34} {'resp':>5} {'c/obra':>6} {'núcleo':>6} {'acerta':>7} {'recall':>7} {'confirm':>8}")
        for r in contra_nucleo_fixo(todas, gab, a.quorum):
            print(f"{r['modelo']:34} {r['obras_respondidas']:5} {r['por_obra']:6} {r['obras_com_nucleo']:6} "
                  f"{r['acerta_nucleo']:7} {r['recall_nucleo']:7} {r['confirmados']:8}")
        return
    for f in a.arquivos:
        d = json.load(open(f))
        cs = d.get("celulas") or d.get("resultados")
        cs = [c for c in cs if c.get("vocab") == a.vocab and (a.lote is None or c.get("lote") == a.lote)]
        print(f"\n{f}  vocab={a.vocab} lote={a.lote} quorum={a.quorum}")
        print(f"{'modelo':24} {'resp':>5} {'c/obra':>6} {'núcleo':>6} {'acerta':>7} {'recall':>7} {'confirm':>8}")
        for r in medir(cs, a.quorum):
            print(f"{r['modelo']:24} {r['obras_respondidas']:5} {r['por_obra']:6} {r['obras_com_nucleo']:6} "
                  f"{r['acerta_nucleo']:7} {r['recall_nucleo']:7} {r['confirmados']:8}")


if __name__ == "__main__":
    main()
