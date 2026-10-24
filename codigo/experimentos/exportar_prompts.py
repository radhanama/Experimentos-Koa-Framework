# -*- coding: utf-8 -*-
"""Exporta os prompts EXATOS dos experimentos do artigo, para o anexo.

Monta cada prompt pelo mesmo caminho do extrator (`_build_prompt` com o bloco de
papéis lido da ontologia, os candidatos por embedding e a troca de variante de
`modelos_extracao._variar_prompt`), sem chamar o LLM. O exemplo usa um professor
e obras reais da amostra de CC; o que muda de um professor para outro é só o
nome, a área, os candidatos e as obras — a instrução é a mesma.

Saída em --dir:
  instrucao_<variante>.txt          o texto da instrução, por variante
  prompt_<variante>__<vocab>.json   o prompt inteiro como vai para a API
  vocab_<modo>.txt                  a lista de conceitos que «controlada»/«tudo» mandam
  papeis.txt                        o bloco de papéis semânticos (da ontologia)
  indice.json                       o que foi gerado, com tamanhos e o exemplo usado

Uso (contêiner; só chamadas de embedding, nenhuma de geração):
    python3 scripts/experimentos/exportar_prompts.py --dir /app/scripts/experimentos/dados_artigo/prompts
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts/experimentos")

from modelos_extracao import VARIANTES, _candidatos_fixos, _driver, _variar_prompt, amostra  # noqa: E402

VOCABS = ["nenhum", "emb10", "emb30", "emb100", "emb300", "controlada", "tudo"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--obras", type=int, default=3, help="obras no prompt de exemplo")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)

    from app.instances import academic_role_extractor as ex
    from app.instances import semantic_roles
    from app.repositories.neo4j_record_repository import fetch_professor_domain
    from ontologies import growth

    driver = _driver()
    item = amostra(driver, 4, 40, a.area, so_resumo=True)[0]      # a amostra Q4/Q6
    prof, obras = item["professor"], item["obras"][: a.obras]
    perfil = fetch_professor_domain(driver, prof)
    dominio = (perfil.get("especialidades") or []) + (perfil.get("areas") or [])
    papeis = semantic_roles.roles_prompt_block(semantic_roles.load_roles())
    trabalhos = [{"uid": o["uid"], "titulo": o["titulo"], "resumo": (o["abstract"] or "")[:1200]}
                 for o in obras]
    # O texto ancorado no embedding é o mesmo do extrator (nome + área + títulos).
    combinado = " . ".join([prof] + dominio + [o["titulo"] for o in item["obras"]])[:6000]

    open(os.path.join(a.dir, "papeis.txt"), "w", encoding="utf-8").write(papeis + "\n")
    indice = {"professor_exemplo": prof, "obras_exemplo": [o["uid"] for o in obras],
              "variantes": ["padrao"] + sorted(VARIANTES), "arquivos": {}}

    for vocab in VOCABS:
        cand = _candidatos_fixos(vocab, driver, growth.embedding_candidates)(combinado, driver)
        if vocab in ("controlada", "tudo"):
            nome = "vocab_%s.txt" % vocab
            open(os.path.join(a.dir, nome), "w", encoding="utf-8").write("\n".join(cand) + "\n")
            indice["arquivos"][nome] = {"rotulos": len(cand)}
        for variante in indice["variantes"]:
            texto = _variar_prompt(ex._build_prompt(prof, dominio, cand, trabalhos, papeis), variante)
            if vocab == "emb30":
                nome = "instrucao_%s.txt" % variante
                open(os.path.join(a.dir, nome), "w", encoding="utf-8").write(
                    json.loads(texto)["instrucao"] + "\n")
                indice["arquivos"][nome] = {"caracteres": len(json.loads(texto)["instrucao"])}
            if vocab in ("controlada", "tudo") and variante != "padrao":
                continue            # 200k tokens por arquivo; o padrão basta de exemplo
            nome = "prompt_%s__%s.json" % (variante, vocab)
            corpo = json.loads(texto)
            open(os.path.join(a.dir, nome), "w", encoding="utf-8").write(
                json.dumps(corpo, ensure_ascii=False, indent=1) + "\n")
            indice["arquivos"][nome] = {"caracteres": len(texto), "candidatos": len(cand)}
        print("%-11s %5d candidatos" % (vocab, len(cand)), flush=True)

    json.dump(indice, open(os.path.join(a.dir, "indice.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("SALVO em", a.dir)
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
