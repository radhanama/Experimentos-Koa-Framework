#!/usr/bin/env python3
"""Validação manual das saídas do nb3 (KOA/BNDES) — amostragem cega, rótulos, métricas e concordância.

Fluxo (fase 2):

  1. amostrar   — de cada execução (diretório com saida/KOA_<contrato>.pl), sorteia até K fatos ESPECÍFICOS
                  do contrato (mesma seleção da métrica do artigo: contract_clause_fact cujo valor normalizado
                  NÃO está em >= 3 das 66 SEM_UFO do Antony — evaluate.boilerplate_values via cli.boilerplate()),
                  com semente fixa random.Random("validacao|" + contrato). Junta os fatos de todas as execuções num
                  POOL CEGO embaralhado (id opaco, sem a execução) + arquivo-chave separado (id -> execução).
                  Também gera, por execução (código cego R01, R02…), a planilha de RECALL: todos os fatos extraídos
                  (metadata + clause_fact) de cada contrato e a lista de itens do gabarito a marcar.
  2. (anotador) preenche rotulos.jsonl: {"id", "label": correct|partial|unsupported|wrong, "clause", "quote", "reason"}
                e recall_rotulos.json: {"R01": {contrato: {item: captured|partial|missed}}}.
  3. avaliar    — precisão por execução e por contrato (correct; correct+partial), recall por item do gabarito.
  4. revisao    — exporta ~20 % dos rótulos (estratificado por rótulo) para o revisor marcar concorda/discorda, com
                  o fato, o trecho do contrato em volta da cláusula citada e o rótulo do anotador.
  5. concordancia — % de concordância e kappa de Cohen depois que as marcas voltarem.

Exemplos:
  python3 rotular.py amostrar --runs ~/projects/koa-bndes/resultados/nb3__gemini-2.5-flash-lite__default__validation10__r1 \
          ~/projects/koa-bndes/resultados/nb3__gemma4-e4b__base__validation10__r1 --out pool_fase2
  python3 rotular.py avaliar --pool pool_fase2 --labels pool_fase2/rotulos.jsonl --recall pool_fase2/recall_rotulos.json
  python3 rotular.py revisao --pool pool_fase2 --labels pool_fase2/rotulos.jsonl --frac 0.2
  python3 rotular.py concordancia --review pool_fase2/revisao_revisor.json

A referência do Antony também pode entrar como "execução": --runs ~/projects/koa-bndes/dados/referencia/contratos_SEM_UFO
(diretório com os .pl direto, sem saida/).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HOME = Path.home()
FRAMEWORK = HOME / "projects/koa-bndes/framework"
sys.path.insert(0, str(FRAMEWORK))
from koa.notebook_port import cli  # noqa: E402  (só importa; não altera nada no framework)
from koa.notebook_port import evaluate as E  # noqa: E402
from koa.notebook_port.prolog_facts import clause_ordinal, read_statements  # noqa: E402

AQUI = Path(__file__).resolve().parent
GABARITO = AQUI / "gabarito.json"
LABELS = ("correct", "partial", "unsupported", "wrong")
K_PADRAO = 15
SEMENTE = "validacao|{contrato}"          # regra registrada: random.Random("validacao|" + nome do contrato sem .txt)


# ----------------------------------------------------------------------------------------------- leitura

def saida_dir(run: Path) -> Path:
    run = Path(run).expanduser()
    return run / "saida" if (run / "saida").is_dir() else run


def nome_run(run: Path) -> str:
    run = Path(run).expanduser().resolve()
    return run.name if run.name != "saida" else run.parent.name


def contrato_texto(stem: str) -> str:
    return (cli.CONTRACT_TXT / f"{stem}.txt").read_text(encoding="utf-8")


def fatos_especificos(pl_text: str, boiler: set) -> list[dict]:
    """Fatos de cláusula específicos (não-boilerplate), na ordem do arquivo — mesmo conjunto que
    evaluate.specific_facts/eval_abox usam (contract_clause_fact/5 seguido de /4)."""
    pf = read_statements(pl_text)
    view = E._abox_view(pf)
    raw = pf.facts("contract_clause_fact", 5) + pf.facts("contract_clause_fact", 4)
    assert len(raw) == len(view["facts"])
    titulo_por_chave = {c["key"]: c["title"] for c in view["clauses"].values()}
    out = []
    for s, (ck, ftype, val) in zip(raw, view["facts"]):
        if E.value_key(val) in boiler:
            continue
        cid = E._s(s.args[1])
        title = view["clauses"].get(cid, {}).get("title", "") or titulo_por_chave.get(ck, "")
        out.append({"clause_id": cid, "clause_key": ck, "clause_title": title, "fact_type": E._s(s.args[2]),
                    "value": E._s(val), "evidence_tag": E._s(s.args[4]) if len(s.args) > 4 else ""})
    return out


def todos_os_fatos(pl_text: str) -> dict:
    """Metadados + fatos de cláusula (todos), para a planilha de recall."""
    pf = read_statements(pl_text)
    meta = [(E._s(s.args[1]), E._s(s.args[2])) for s in pf.facts("contract_metadata", 3)]
    meta += [(E._s(s.args[1]), E._s(s.args[2])) for s in pf.facts("contract_metadata_raw", 4)]
    facts = [(E._s(s.args[1]), E._s(s.args[2]), E._s(s.args[3]))
             for s in pf.facts("contract_clause_fact", 5) + pf.facts("contract_clause_fact", 4)
             + pf.facts("contract_clause_fact_raw", 5)]
    return {"metadata": meta, "clause_facts": facts}


def amostra_contrato(pl_text: str, contrato: str, boiler: set, k: int = K_PADRAO) -> tuple[list[dict], int]:
    fatos = fatos_especificos(pl_text, boiler)
    rng = random.Random(SEMENTE.format(contrato=contrato))
    idx = sorted(rng.sample(range(len(fatos)), min(k, len(fatos))))
    return [dict(fatos[i], idx_no_arquivo=i) for i in idx], len(fatos)


# ----------------------------------------------------------------------------------------------- amostrar

def cmd_amostrar(a) -> None:
    contratos = cli.CONTRACT_SETS.get(a.contracts) or [c.strip() for c in a.contracts.split(";") if c.strip()]
    boiler = cli.boilerplate()
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    runs = [Path(r).expanduser() for r in a.runs]
    nomes = [nome_run(r) for r in runs]
    if len(set(nomes)) != len(nomes):
        sys.exit("nomes de execução repetidos: " + ", ".join(nomes))
    rng_cod = random.Random("codigos|" + "|".join(sorted(nomes)))
    codigos = [f"R{i + 1:02d}" for i in range(len(runs))]
    rng_cod.shuffle(codigos)
    pool, chave, resumo = [], {}, {}
    for run, nome, cod in zip(runs, nomes, codigos):
        sd = saida_dir(run)
        resumo[nome] = {"codigo": cod, "contratos": {}}
        rec_dir = out / "recall" / cod
        rec_dir.mkdir(parents=True, exist_ok=True)
        for c in contratos:
            pl = sd / cli.sem_name(c)
            if not pl.exists():
                resumo[nome]["contratos"][c] = {"arquivo": None, "n_especificos": 0, "n_amostra": 0}
                continue
            txt = pl.read_text(encoding="utf-8", errors="replace")
            am, n = amostra_contrato(txt, c, boiler, a.k)
            resumo[nome]["contratos"][c] = {"arquivo": str(pl), "n_especificos": n, "n_amostra": len(am)}
            for f in am:
                pool.append({"contract": c, **f, "_run": nome})
            todos = todos_os_fatos(txt)
            (rec_dir / f"{c}.json").write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")
    rng = random.Random("pool|" + "|".join(sorted(nomes)))
    rng.shuffle(pool)
    with (out / "pool.jsonl").open("w", encoding="utf-8") as fh:
        for f in pool:
            run = f.pop("_run")
            fid = "F" + hashlib.sha1(f"{run}|{f['contract']}|{f['idx_no_arquivo']}".encode()).hexdigest()[:8]
            chave[fid] = {"run": run, "contract": f["contract"], "idx_no_arquivo": f.pop("idx_no_arquivo")}
            fh.write(json.dumps({"id": fid, **f, "label": None, "clause": None, "quote": None, "reason": None},
                                ensure_ascii=False) + "\n")
    (out / "CHAVE_NAO_ABRIR_ANTES_DE_ROTULAR.json").write_text(
        json.dumps({"fatos": chave, "codigos_recall": {n: resumo[n]["codigo"] for n in nomes}, "resumo": resumo,
                    "regra_semente": "random.Random('validacao|'+contrato), k=%d, fatos específicos = valor fora do "
                                     "boilerplate (>=3 das 66 SEM_UFO)" % a.k},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    gab = json.loads(GABARITO.read_text(encoding="utf-8"))
    modelo = {cod: {c: {it: None for it, v in gab["contratos"][c]["itens"].items() if v}
                    for c in contratos if c in gab["contratos"]} for cod in codigos}
    (out / "recall_rotulos.template.json").write_text(json.dumps(modelo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"pool: {len(pool)} fatos de {len(runs)} execuções -> {out/'pool.jsonl'}")
    print(f"chave (não abrir antes de rotular): {out/'CHAVE_NAO_ABRIR_ANTES_DE_ROTULAR.json'}")
    print(f"recall: planilhas em {out/'recall'}/<código>/, modelo em {out/'recall_rotulos.template.json'}")


# ----------------------------------------------------------------------------------------------- métricas

def ler_rotulos(path: Path) -> dict[str, dict]:
    path = Path(path).expanduser()
    if path.suffix == ".jsonl":
        return {d["id"]: d for d in (json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip())}
    d = json.loads(path.read_text(encoding="utf-8"))
    return {x["id"]: x for x in (d if isinstance(d, list) else d["rotulos"])}


def precisao(rotulos: list[str]) -> dict:
    c = Counter(rotulos)
    n = sum(c[l] for l in LABELS)
    return {"n": n, **{l: c[l] for l in LABELS},
            "p_correct": round(c["correct"] / n, 4) if n else None,
            "p_correct_partial": round((c["correct"] + c["partial"]) / n, 4) if n else None}


def recall_de(marcas: dict[str, dict[str, str]]) -> dict:
    """marcas: {contrato: {item: captured|partial|missed}} -> recall por item e geral (estrito e com parcial=0,5)."""
    por_item = defaultdict(Counter)
    for c, itens in marcas.items():
        for it, m in itens.items():
            if m:
                por_item[it][m] += 1
    def r(cn: Counter) -> dict:
        n = cn["captured"] + cn["partial"] + cn["missed"]
        return {"n": n, **dict(cn), "recall": round(cn["captured"] / n, 4) if n else None,
                "recall_parcial_meio": round((cn["captured"] + 0.5 * cn["partial"]) / n, 4) if n else None}
    tot = sum(por_item.values(), Counter())
    return {"por_item": {it: r(cn) for it, cn in sorted(por_item.items())}, "geral": r(tot)}


def cmd_avaliar(a) -> None:
    pool_dir = Path(a.pool).expanduser()
    chave = json.loads((pool_dir / "CHAVE_NAO_ABRIR_ANTES_DE_ROTULAR.json").read_text(encoding="utf-8"))
    rot = ler_rotulos(a.labels)
    by_run = defaultdict(list)
    by_run_c = defaultdict(lambda: defaultdict(list))
    faltam = []
    for fid, k in chave["fatos"].items():
        lab = (rot.get(fid) or {}).get("label")
        if lab not in LABELS:
            faltam.append(fid)
            continue
        by_run[k["run"]].append(lab)
        by_run_c[k["run"]][k["contract"]].append(lab)
    res = {"precisao": {run: {"geral": precisao(l), "por_contrato": {c: precisao(x) for c, x in by_run_c[run].items()}}
                        for run, l in by_run.items()},
           "sem_rotulo": len(faltam)}
    if a.recall:
        rec = json.loads(Path(a.recall).expanduser().read_text(encoding="utf-8"))
        cod2run = {v: k for k, v in chave["codigos_recall"].items()}
        res["recall"] = {cod2run.get(cod, cod): recall_de(m) for cod, m in rec.items()}
    # cobertura: contratos sem arquivo contam como recall 0 se o anotador marcar 'missed' (recomendado)
    res["cobertura"] = {run: {c: v["arquivo"] is not None for c, v in r["contratos"].items()}
                        for run, r in chave["resumo"].items()}
    out = pool_dir / "metricas.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'execução':60s} {'n':>4s} {'P(c)':>6s} {'P(c+p)':>7s} {'R':>6s}")
    for run, r in res["precisao"].items():
        g = r["geral"]
        rr = res.get("recall", {}).get(run, {}).get("geral", {}).get("recall")
        print(f"{run[:60]:60s} {g['n']:4d} {g['p_correct'] or 0:6.3f} {g['p_correct_partial'] or 0:7.3f} "
              f"{'' if rr is None else f'{rr:6.3f}'}")
    if faltam:
        print(f"atenção: {len(faltam)} fatos do pool sem rótulo válido")
    print(f"-> {out}")


# ----------------------------------------------------------------------------------------------- revisão humana

def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def trecho(contrato: str, clause: str | None, quote: str | None, fact_value: str = "", raio: int = 500) -> str:
    """Trecho do contrato em volta da citação (ou do título da cláusula citada)."""
    txt = _norm(contrato_texto(contrato))
    low = txt.lower()
    pos = -1
    for alvo in [p for p in (quote or "").split("...") if len(p.strip()) > 15] + [fact_value[:80]]:
        pos = low.find(_norm(alvo).lower())
        if pos >= 0:
            break
    if pos < 0 and clause:
        o = clause_ordinal(clause)
        if o is not None:
            for m in re.finditer(r"CL[ÁA]USULA\s+[A-ZÇÉÍÓÚÂÊÔÃÕ ]+?\s*[–-]", txt):
                if clause_ordinal(m.group(0)) == o:
                    pos = m.start()
                    break
    if pos < 0:
        return "(trecho não localizado automaticamente — conferir no contrato)"
    ini, fim = max(0, pos - raio), min(len(txt), pos + raio)
    return ("…" if ini else "") + txt[ini:fim] + ("…" if fim < len(txt) else "")


def cmd_revisao(a) -> None:
    pool_dir = Path(a.pool).expanduser()
    rot = ler_rotulos(a.labels)
    pool = {d["id"]: d for d in (json.loads(l) for l in (pool_dir / "pool.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())}
    estratos = defaultdict(list)
    for fid, r in sorted(rot.items()):
        if r.get("label") in LABELS:
            estratos[r["label"]].append(fid)
    rng = random.Random(a.seed)
    escolhidos = []
    for lab in LABELS:
        ids = estratos.get(lab, [])
        if ids:
            escolhidos += rng.sample(ids, max(1, math.ceil(a.frac * len(ids))))
    rng.shuffle(escolhidos)
    itens = []
    for fid in escolhidos:
        f, r = pool.get(fid, {}), rot[fid]
        itens.append({"id": fid, "contract": f.get("contract") or r.get("contract"),
                      "fact": {k: f.get(k, r.get(k)) for k in ("clause_id", "clause_title", "fact_type", "value")},
                      "rotulo_anotador": r["label"], "clausula_citada": r.get("clause"), "citacao": r.get("quote"),
                      "motivo": r.get("reason"),
                      "trecho_contrato": trecho(f.get("contract") or r["contract"], r.get("clause"), r.get("quote"),
                                                f.get("value") or r.get("value") or ""),
                      "revisor": None, "rotulo_revisor": None, "comentario": None})
    out = Path(a.out).expanduser() if a.out else pool_dir / "revisao_revisor.json"
    out.write_text(json.dumps({"instrucoes": "Para cada item: 'revisor' = 'concorda' ou 'discorda'; se discordar, "
                                             "'rotulo_revisor' = correct|partial|unsupported|wrong. Rótulos: correct = o "
                                             "contrato diz isso; partial = tema certo, detalhe errado/incompleto; "
                                             "unsupported = não está no contrato; wrong = contradiz o contrato.",
                               "amostra": {"frac": a.frac, "seed": a.seed, "por_rotulo": {l: len(estratos.get(l, [])) for l in LABELS}},
                               "itens": itens}, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Revisão dos rótulos — {len(itens)} itens", "",
          "Marque em `revisao_revisor.json` (campo `revisor`: concorda/discorda; se discordar, `rotulo_revisor`).", ""]
    for i, it in enumerate(itens, 1):
        md += [f"## {i}. {it['id']} — {it['contract']}", "",
               f"- **Fato**: `{it['fact']['fact_type']}` em `{it['fact']['clause_id']}`: «{it['fact']['value']}»",
               f"- **Rótulo do anotador**: **{it['rotulo_anotador']}** — {it['motivo'] or ''}",
               f"- **Citação**: {it['clausula_citada'] or ''} — «{it['citacao'] or ''}»", "",
               "> " + it["trecho_contrato"], ""]
    out.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(itens)} itens -> {out} (+ .md)")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return round((po - pe) / (1 - pe), 4) if pe < 1 else 1.0


def cmd_concordancia(a) -> None:
    d = json.loads(Path(a.review).expanduser().read_text(encoding="utf-8"))
    eu, ela, pend = [], [], 0
    for it in d["itens"]:
        m = (it.get("revisor") or "").strip().lower()
        if m.startswith("conc"):
            eu.append(it["rotulo_anotador"]); ela.append(it["rotulo_anotador"])
        elif m.startswith("disc"):
            if it.get("rotulo_revisor") not in LABELS:
                pend += 1
                continue
            eu.append(it["rotulo_anotador"]); ela.append(it["rotulo_revisor"])
        else:
            pend += 1
    n = len(eu)
    pct = round(sum(x == y for x, y in zip(eu, ela)) / n, 4) if n else None
    # binário: aceitável (correct/partial) x não (unsupported/wrong)
    bi = lambda l: "ok" if l in ("correct", "partial") else "nok"
    res = {"n": n, "pendentes": pend, "concordancia": pct, "kappa": cohen_kappa(eu, ela),
           "kappa_binario_ok_nok": cohen_kappa([bi(x) for x in eu], [bi(x) for x in ela]),
           "matriz": {f"{x}->{y}": c for (x, y), c in Counter(zip(eu, ela)).items()},
           "nota": "amostra estratificada por rótulo (não proporcional): kappa descreve a amostra revisada"}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    Path(a.review).expanduser().with_name("concordancia.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


# ----------------------------------------------------------------------------------------------- COM_UFO (nb4)

SEMENTE_UFO = "validacao-ufo|{contrato}"   # random.Random("validacao-ufo|" + contrato), até K relações por contrato


def com_ufo_de(contrato: str) -> Path | None:
    """Arquivo COM_UFO do Antony para o contrato (pelo source_file do *_trace.json, evita colisões de id)."""
    return cli.com_ref_for(cli.sem_name(contrato))


def relacoes_ufo(pl_text: str) -> list[dict]:
    """legal_relation_instance/4 da seção gerada, na ordem do arquivo, com o rótulo legível da ação."""
    pf = read_statements(E.generated_section(pl_text))
    labels = {E._s(s.args[0]): E._s(s.args[1]) for s in pf.facts("action_label", 2)}
    out = []
    for s in pf.facts("legal_relation_instance", 4):
        cl, tipo, portador, acao = (E._s(a) for a in s.args)
        out.append({"clause_id": cl, "clause_key": E.clause_key(cl), "relation": tipo, "bearer": portador,
                    "action": acao, "action_label": labels.get(acao, "")})
    return out


def amostra_ufo(pl_text: str, contrato: str, k: int = K_PADRAO) -> tuple[list[dict], int]:
    rel = relacoes_ufo(pl_text)
    rng = random.Random(SEMENTE_UFO.format(contrato=contrato))
    idx = sorted(rng.sample(range(len(rel)), min(k, len(rel))))
    return [dict(rel[i], idx_no_arquivo=i) for i in idx], len(rel)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("amostrar"); s.add_argument("--runs", nargs="+", required=True)
    s.add_argument("--out", required=True); s.add_argument("--k", type=int, default=K_PADRAO)
    s.add_argument("--contracts", default="validation10")
    s = sp.add_parser("avaliar"); s.add_argument("--pool", required=True); s.add_argument("--labels", required=True)
    s.add_argument("--recall", default=None)
    s = sp.add_parser("revisao"); s.add_argument("--pool", required=True); s.add_argument("--labels", required=True)
    s.add_argument("--frac", type=float, default=0.2); s.add_argument("--seed", default="revisao-radha")
    s.add_argument("--out", default=None)
    s = sp.add_parser("concordancia"); s.add_argument("--review", required=True)
    a = ap.parse_args()
    {"amostrar": cmd_amostrar, "avaliar": cmd_avaliar, "revisao": cmd_revisao, "concordancia": cmd_concordancia}[a.cmd](a)


if __name__ == "__main__":
    main()
