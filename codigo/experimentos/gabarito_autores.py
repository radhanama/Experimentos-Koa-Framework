# -*- coding: utf-8 -*-
"""Gabarito sem juiz: as palavras-chave que o PRÓPRIO autor deu a cada produção.

O XML do Lattes traz <PALAVRAS-CHAVE PALAVRA-CHAVE-1..6> por produção; a ingestão
não as carrega. Aqui elas são lidas do zip do professor e casadas às produções do
grafo pelo título normalizado.

  construir  → JSON {uid: {"professor", "titulo", "kw": [...]}} + estatística de volume
  avaliar    → por célula de experimento: recall (palavras do autor achadas entre os
               conceitos extraídos) e precisão (conceitos que batem com alguma palavra),
               casando por similaridade de embedding (o autor escreve em PT, o
               extrator em EN) acima de --limiar, e também por igualdade normalizada.

Uso (contêiner):
    python3 scripts/experimentos/gabarito_autores.py construir --saida /tmp/gabarito_autores.json
    python3 scripts/experimentos/gabarito_autores.py avaliar --gabarito /tmp/gabarito_autores.json \
        /tmp/cen_ontologia.json [...]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

RAIZ_CVS = "/app/dados/CVsLattes_profs_alunos_funcs"


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower()).encode("ascii", "ignore").decode()
    return " ".join(re.split(r"[^a-z0-9]+", t)).strip()


def producoes_do_xml(caminho_zip: str) -> list[tuple[str, list[str]]]:
    """(título, palavras-chave) de toda produção do CV que tem PALAVRAS-CHAVE."""
    with zipfile.ZipFile(caminho_zip) as z:
        nome = next(n for n in z.namelist() if n.endswith(".xml"))
        raiz = ET.fromstring(z.read(nome))
    saida = []
    for el in raiz.iter():
        pk = el.find("PALAVRAS-CHAVE")
        if pk is None:
            continue
        kws = [v.strip() for k, v in sorted(pk.attrib.items())
               if k.startswith("PALAVRA-CHAVE") and v.strip()]
        titulo = ""
        for filho in el:
            if filho.tag.startswith("DADOS-BASICOS"):
                titulo = next((v for k, v in filho.attrib.items()
                               if k.startswith("TITULO") and not k.endswith("INGLES") and v), "")
                break
        if titulo:
            saida.append((titulo, kws))
    return saida


def construir(a) -> None:
    from modelos_extracao import _driver
    zips = {os.path.basename(z)[:-4]: z for z in
            glob.glob(RAIZ_CVS + "/**/*.zip", recursive=True)}
    driver = _driver()
    with driver.session() as s:
        profs = s.run(
            "MATCH (p:Professor)-[:ATUA_EM]->(a:AreaAtuacao) WHERE a.area CONTAINS $A "
            "AND p.lattes IS NOT NULL RETURN DISTINCT p.nome AS nome, p.lattes AS lattes",
            A=a.area).data()
        gab, est = {}, defaultdict(int)
        for p in profs:
            lid = re.sub(r"\D", "", str(p["lattes"]))[-16:]
            if lid not in zips:
                est["sem_zip"] += 1
                continue
            try:
                prods = producoes_do_xml(zips[lid])
            except Exception:
                est["xml_ruim"] += 1
                continue
            est["profs"] += 1
            est["prod_xml_com_campo"] += len(prods)
            com_kw = {norm(t): (t, k) for t, k in prods if k}
            est["prod_xml_com_kw"] += len(com_kw)
            for r in s.run("MATCH (:Professor {nome:$n})-[:PRODUZIU]->(x:Producao) "
                           "WHERE x.titulo IS NOT NULL "
                           "RETURN coalesce(x.ontologyId, toString(id(x))) AS uid, x.titulo AS t, "
                           "coalesce(x.abstract,'') <> '' AS tem_resumo", n=p["nome"]):
                est["prod_grafo"] += 1
                achado = com_kw.get(norm(r["t"]))
                if achado:
                    est["prod_grafo_com_kw"] += 1
                    est["com_kw_e_resumo"] += bool(r["tem_resumo"])
                    gab[r["uid"]] = {"professor": p["nome"], "titulo": r["t"], "kw": achado[1]}
    json.dump({"area": a.area, "estatistica": dict(est), "gabarito": gab},
              open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(dict(est), indent=1))


def avaliar(a) -> None:
    import numpy as np
    from configuracao import construir_embedder
    emb = construir_embedder()
    gab = json.load(open(a.gabarito))["gabarito"]
    # Células antigas não guardam a amostra (_tam): sem ela, obra não respondida
    # sumiria do denominador e o recall do modelo fraco sairia inflado.
    uids_amostra = set(json.load(open(a.uids))) if a.uids else set()
    cache: dict[str, np.ndarray] = {}

    def vetores(textos):
        falta = [t for t in dict.fromkeys(textos) if t not in cache]
        for i in range(0, len(falta), 100):
            for t, v in zip(falta[i:i + 100], emb.encode_batch(falta[i:i + 100])):
                v = np.asarray(v, dtype=float)
                cache[t] = v / (np.linalg.norm(v) or 1.0)
        return [cache[t] for t in textos]

    linhas_json, por_obra = [], []
    print("%-34s %-11s %-16s %5s %6s %7s %7s %7s %7s" % (
        "modelo/prompt", "vocab", "texto", "obras", "c/obra", "rec_emb", "prec_emb", "rec_eq", "acerta"))
    for f in a.arquivos:
        d = json.load(open(f))
        for c in d.get("celulas") or d.get("resultados"):
            por = defaultdict(set)
            for p in c.get("_pares", []):
                uid, _, conc = p.partition("|")
                por[uid].add(conc.replace("_", " "))
            # Só obras do gabarito que estavam NESTA amostra (as respondidas e as não)
            amostra = set(c.get("_tam", {})) or uids_amostra or {u for u in por}
            obras = [u for u in amostra if u in gab]
            if not obras:
                continue
            rec_n = rec_d = prec_n = prec_d = eq = acerta = n_conc = 0
            obra_a_obra = {}
            for u in obras:
                kws = gab[u]["kw"]
                conc = sorted(por.get(u, ()))
                n_conc += len(conc)
                rec_d += len(kws)
                eq += sum(1 for k in kws if norm(k) in {norm(x) for x in conc})
                if not conc:
                    obra_a_obra[u] = [0, 0, 0]
                    continue
                vk, vc = np.array(vetores(kws)), np.array(vetores(conc))
                sim = vk @ vc.T
                rec_n += int((sim.max(axis=1) >= a.limiar).sum())
                prec_n += int((sim.max(axis=0) >= a.limiar).sum())
                prec_d += len(conc)
                acerta += bool((sim >= a.limiar).any())
                # [acertou, nº de conceitos, nº de conceitos que batem com alguma palavra]
                obra_a_obra[u] = [int(bool((sim >= a.limiar).any())), len(conc),
                                  int((sim.max(axis=0) >= a.limiar).sum())]
            print("%-34s %-11s %-16s %5d %6.2f %7.3f %7.3f %7.3f %7.3f" % (
                "%s/%s" % (c["modelo"], c.get("prompt", "padrao")), c.get("vocab"), c.get("texto"),
                len(obras), n_conc / len(obras), rec_n / max(1, rec_d), prec_n / max(1, prec_d),
                eq / max(1, rec_d), acerta / len(obras)))
            linhas_json.append({
                "arquivo": os.path.basename(f), "modelo": c["modelo"],
                "prompt": c.get("prompt", "padrao"), "vocab": c.get("vocab"),
                "texto": c.get("texto"), "lote": c.get("lote"), "rep": c.get("rep", "r1"),
                "limiar": a.limiar, "obras_gabarito": len(obras),
                "c_obra": round(n_conc / len(obras), 3),
                "rec": round(rec_n / max(1, rec_d), 3), "prec": round(prec_n / max(1, prec_d), 3),
                "rec_eq": round(eq / max(1, rec_d), 3), "acerta": round(acerta / len(obras), 3)})
            por_obra.append({**linhas_json[-1], "obras": obra_a_obra})
    if a.por_obra:
        # o acerto obra a obra, para intervalos de confiança pareados (bootstrap)
        json.dump(por_obra, open(a.por_obra, "w"), ensure_ascii=False)
    if a.json:
        # Acumula: a mesma (arquivo, célula, limiar) avaliada de novo substitui a anterior.
        chave = lambda r: (r["arquivo"], r["modelo"], r["prompt"], r["vocab"], r["texto"],
                           str(r["lote"]), r["rep"], r["limiar"])
        antigas = json.load(open(a.json)) if os.path.exists(a.json) else []
        novas = {chave(r) for r in linhas_json}
        json.dump([r for r in antigas if chave(r) not in novas] + linhas_json,
                  open(a.json, "w"), ensure_ascii=False, indent=1)


def calibrar(a) -> None:
    """Mostra pares palavra-do-autor × conceito com a similaridade, para escolher o limiar."""
    import numpy as np
    from configuracao import construir_embedder
    emb = construir_embedder()
    gab = json.load(open(a.gabarito))["gabarito"]
    d = json.load(open(a.arquivos[0]))
    c = (d.get("celulas") or d.get("resultados"))[0]
    por = defaultdict(set)
    for p in c["_pares"]:
        uid, _, conc = p.partition("|")
        por[uid].add(conc.replace("_", " "))
    n = 0
    for u, conc in por.items():
        if u not in gab or n >= 25:
            continue
        n += 1
        kws, conc = gab[u]["kw"], sorted(conc)
        vk = [np.asarray(v) / np.linalg.norm(v) for v in emb.encode_batch(kws)]
        vc = [np.asarray(v) / np.linalg.norm(v) for v in emb.encode_batch(conc)]
        for k, v in zip(kws, vk):
            sims = sorted(((float(v @ w), x) for x, w in zip(conc, vc)), reverse=True)[:2]
            print("%-40s | %s" % (k[:40], "  ".join("%.2f %s" % s for s in sims)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["construir", "avaliar", "calibrar"])
    ap.add_argument("arquivos", nargs="*")
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--saida", default="/tmp/gabarito_autores.json")
    ap.add_argument("--gabarito", default="/tmp/gabarito_autores.json")
    ap.add_argument("--limiar", type=float, default=0.8)
    ap.add_argument("--uids", help="JSON [uid] da amostra, para células sem _tam")
    ap.add_argument("--por-obra", help="grava [acertou, conceitos, conceitos que batem] por obra de cada célula")
    ap.add_argument("--json", help="acumula as métricas por célula neste JSON (tabela de resultados)")
    a = ap.parse_args()
    {"construir": construir, "avaliar": avaliar, "calibrar": calibrar}[a.acao](a)


if __name__ == "__main__":
    main()
