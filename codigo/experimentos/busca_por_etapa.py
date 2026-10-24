# -*- coding: utf-8 -*-
"""Q5 — quais etapas da BUSCA precisam de um modelo melhor.

Roda as 34 perguntas da bateria (sem juiz) com o modelo trocado POR JOB do
`BuscaPipeline`. A referência usa o modelo forte em todas as etapas; cada
variante põe o modelo fraco numa etapa só (ou em todas). A etapa cuja troca
mais afasta a resposta da referência é a que precisa de modelo melhor.

Mede, por pergunta, contra a referência: mesma intenção, átomos ancorados
(jaccard), top-3 de pessoas (sobreposição), zero resultado, erro. A referência
roda DUAS vezes — a concordância dela consigo mesma é o piso de ruído.

Ressalvas: o que roda antes do pipeline em `generate_query` usa sempre o
modelo forte; o cache de palavras-chave (`_KW_CACHE`) é limpo a cada rodada,
senão a etapa trocada reaproveitaria a saída do modelo anterior.

Uso (dentro do contêiner):
    python3 scripts/experimentos/busca_por_etapa.py --forte gemini-3.5-flash \
        --fraco gemini-3.1-flash-lite --plano ref,ref,todas,etapa:busca_gerar_consulta
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import logging
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "/app")
logging.basicConfig(level=logging.ERROR)

KB_PADRAO = "/app/output/koa_academic/KOA_academic_kb.pl"
ETAPAS_COM_LLM = ["busca_extrair_entidades", "busca_pessoa_ou_tema", "busca_resolver_topico",
                  "busca_gerar_consulta", "busca_executar_consulta",
                  "busca_evidencia_combinada", "busca_explicar_evidencia"]


def perguntas() -> list[tuple[str, str]]:
    arv = ast.parse(io.open("/app/scripts/verificacoes/bateria_ui.py", encoding="utf-8").read())
    return next(ast.literal_eval(n.value) for n in arv.body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PERGUNTAS")


def instalar_troca_por_etapa():
    """Substitui BuscaPipeline.run por uma versão que escolhe o LLM por job."""
    from koa.workflows.pipeline import Pipeline
    from app.instances.pipelines import busca_pipeline as bp
    from app.instances.jobs.search.pipeline.estado import deve_continuar, estado, resposta

    estado_troca = {"mapa": {}, "padrao": None}

    def run(self, box):
        for job in self.build().jobs:
            if resposta(box) is not None:
                break
            llm = estado_troca["mapa"].get(job.job_name, estado_troca["padrao"])
            if llm is not None:
                estado(box).llm = llm
            try:
                Pipeline([job], name=self.name).run(box, should_continue_after=deve_continuar)
            except Exception as exc:
                estado(box).decidir(job.job_name, "etapa pulada", str(exc)[:80])
        return box

    bp.BuscaPipeline.run = run
    return estado_troca


def rodar_bateria(pergs, *, kb, embedder, driver, llm_base) -> list[dict]:
    from app.instances.busca import conceitos
    from app.instances.jobs.search.pipeline.pipeline_busca import generate_query
    conceitos._KW_CACHE.clear()
    saida = []
    for cid, q in pergs:
        t0 = time.time()
        reg = {"id": cid}
        try:
            ctx = generate_query(q, kb=kb, embedder=embedder, driver=driver, llm=llm_base)
            reg.update({"intent": ctx.get("intent"),
                        "atoms": sorted(ctx.get("atoms") or []),
                        "n": len(ctx.get("results") or []),
                        "top": [str(r) for r in (ctx.get("results") or [])[:3]],
                        "erro": ctx.get("error")})
        except Exception as exc:
            reg.update({"intent": "EXCECAO", "atoms": [], "n": 0, "top": [], "erro": str(exc)[:160]})
        reg["s"] = round(time.time() - t0, 1)
        saida.append(reg)
    return saida


def comparar(ref: list[dict], var: list[dict]) -> dict:
    R = {r["id"]: r for r in ref}
    intent = atoms = top = 0.0
    n = 0
    for v in var:
        r = R.get(v["id"])
        if not r:
            continue
        n += 1
        intent += v["intent"] == r["intent"]
        a, b = set(v["atoms"]), set(r["atoms"])
        atoms += (len(a & b) / len(a | b)) if (a | b) else 1.0
        t, u = set(v["top"]), set(r["top"])
        top += (len(t & u) / len(t | u)) if (t | u) else 1.0
    return {"intent_igual": round(intent / n, 3) if n else 0.0,
            "atoms_jaccard": round(atoms / n, 3) if n else 0.0,
            "top3_jaccard": round(top / n, 3) if n else 0.0}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--forte", default="gemini-3.5-flash")
    ap.add_argument("--fraco", default="gemini-3.1-flash-lite")
    ap.add_argument("--plano", default="ref,ref,todas," + ",".join("etapa:" + e for e in ETAPAS_COM_LLM))
    ap.add_argument("--kb", default=KB_PADRAO)
    ap.add_argument("--saida", default="/tmp/busca_por_etapa.json")
    ap.add_argument("--limite", type=int, default=0, help="só as N primeiras perguntas (teste)")
    a = ap.parse_args()

    from app.services.koa_search_service import carregar_kb_completa
    from app.utils.gemini_model import GeminiRotatingModel
    from app.repositories.neo4j_record_repository import connect
    from configuracao import chaves_gemini, construir_embedder, neo4j_senha, neo4j_uri, neo4j_usuario

    llms: dict[str, object] = {}

    def llm(nome: str):
        if nome not in llms:
            llms[nome] = GeminiRotatingModel(chaves_gemini(), nome)
        return llms[nome]

    kb, err = carregar_kb_completa(Path(a.kb), llm(a.forte))
    if kb is None:
        print("KB não carregou:", err)
        return 1
    embedder = construir_embedder()
    driver = connect(neo4j_uri(), neo4j_usuario(), neo4j_senha())
    troca = instalar_troca_por_etapa()
    pergs = perguntas()[: a.limite or None]

    resultado = {"forte": a.forte, "fraco": a.fraco, "kb": a.kb, "perguntas": len(pergs), "rodadas": []}
    ref = None
    for i, item in enumerate([p.strip() for p in a.plano.split(",") if p.strip()], 1):
        if item == "ref":
            troca["padrao"], troca["mapa"] = llm(a.forte), {}
        elif item == "todas" or item.startswith("todas:"):
            modelo = item.split(":", 1)[1] if ":" in item else a.fraco
            troca["padrao"], troca["mapa"] = llm(modelo), {}
        elif item.startswith("etapa:"):
            troca["padrao"], troca["mapa"] = llm(a.forte), {item.split(":", 1)[1]: llm(a.fraco)}
        else:
            print("item de plano desconhecido:", item)
            continue
        t0 = time.time()
        saida = rodar_bateria(pergs, kb=kb, embedder=embedder, driver=driver, llm_base=llm(a.forte))
        rod = {"rodada": item, "segundos": round(time.time() - t0),
               "zeros": sum(1 for r in saida if not r["n"]),
               "erros": sum(1 for r in saida if r.get("erro") or r["intent"] in ("EXCECAO", "error")),
               "s_medio": round(sum(r["s"] for r in saida) / len(saida), 1),
               "respostas": saida}
        if ref is None:
            ref = saida
        else:
            rod.update(comparar(ref, saida))
        resultado["rodadas"].append(rod)
        print("[%2d] %-36s zeros=%-2d erros=%-2d intent=%s atoms=%s top3=%s  %ds"
              % (i, item[:36], rod["zeros"], rod["erros"], rod.get("intent_igual", "ref"),
                 rod.get("atoms_jaccard", "—"), rod.get("top3_jaccard", "—"), rod["segundos"]),
              flush=True)
        json.dump(resultado, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print("SALVO:", a.saida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
