# -*- coding: utf-8 -*-
"""Extração de papéis sob variação de MODELO, VOCABULÁRIO e TAMANHO DO TEXTO.

Responde, sem juiz, as perguntas do artigo:

* **modelo** — até onde um modelo mais fraco serve? (`--modelos`)
* **vocabulário no contexto** — recuperar ~30 conceitos por embedding ajuda, ou
  tanto faz mandar nada / mandar muito? (`--vocab`)
* **tamanho do texto** — título só vs. título+resumo, e lote de 20/80/200
  trabalhos por chamada: texto maior extrai pior? (`--texto`, `--lote`)

Por que sem juiz: na nossa própria bateria o modelo-juiz muda o resultado mais
que o sistema (±7pp de ruído, e o pódio inverte com a troca do juiz). Aqui as
métricas são objetivas e a comparação é PAREADA — os mesmos professores, as
mesmas obras, para todo modelo:

  json_ok            a resposta era JSON parseável
  cobertura          obras devolvidas ÷ obras DISTINTAS enviadas (o prompt exige todas;
                     coautoria entre professores da amostra vai em dois lotes)
  fatos              linhas Prolog produzidas
  conceitos          conceitos distintos extraídos
  controlados        conceitos que são do vocabulário CONTROLADO (CSO/VIVO)
  papel_fora         papéis fora do catálogo (vira unmapped knowledge)
  segundos           tempo de parede
  jaccard_ref        concordância com o modelo de referência, por par (obra, conceito)

Uso (dentro do contêiner):
    python3 scripts/experimentos/modelos_extracao.py \
        --modelos gemini-2.5-flash-lite,gemini-3.5-flash \
        --amostra 6 --max-obras 40 [--vocab emb30] [--texto titulo+resumo] [--lote 80]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, "/app")

LINHA = re.compile(r"^\s*([a-z_][\w]*)\s*\(\s*'([^']*)'\s*,\s*'([^']*)'\s*\)\s*\.")
REF_PADRAO = "gemini-2.5-flash-lite"      # o gerador de produção, base da comparação


def _driver():
    from configuracao import neo4j_credenciais
    from neo4j import GraphDatabase
    uri, u, p = neo4j_credenciais()
    return GraphDatabase.driver(uri, auth=(u, p))


def amostra(driver, n_profs: int, max_obras: int, area: str,
            so_resumo: bool = False, resumo_min: int = 0, min_obras: int = 10) -> list[dict]:
    """Professores com mais obras na área, e as obras de cada um.

    Determinístico (ordem por nome) para que toda condição veja o MESMO corpus.
    `so_resumo`: só obras COM resumo — para a comparação título × título+resumo
    não ser diluída pelos 93% que não têm resumo nenhum.
    """
    filtro = "AND coalesce(x.abstract,'') <> '' " if so_resumo else ""
    if resumo_min:       # textos LONGOS: só aí cortar ou não o resumo faz diferença
        filtro += "AND size(coalesce(x.abstract,'')) >= %d " % resumo_min
    with driver.session() as s:
        nomes = [r["nome"] for r in s.run(
            "MATCH (p:Professor)-[:ATUA_EM]->(a:AreaAtuacao) WHERE a.area CONTAINS $A "
            "AND NOT coalesce(p.situacao,'') IN ['DEMITIDO'] "
            "MATCH (p)-[:PRODUZIU]->(x:Producao) WHERE x.titulo IS NOT NULL " + filtro +
            "WITH p, count(x) AS n WHERE n >= $MIN "
            "RETURN p.nome AS nome ORDER BY n DESC, p.nome LIMIT $N",
            A=area, N=n_profs, MIN=min_obras)]
        saida = []
        for nome in sorted(nomes):
            obras = s.run(
                "MATCH (p:Professor {nome:$n})-[:PRODUZIU]->(x:Producao) "
                "WHERE x.titulo IS NOT NULL " + filtro +
                "RETURN coalesce(x.ontologyId, toString(id(x))) AS uid, x.titulo AS titulo, "
                "coalesce(x.abstract,'') AS abstract "
                "ORDER BY uid LIMIT $M", n=nome, M=max_obras).data()
            if obras:
                saida.append({"professor": nome, "obras": obras})
    return saida


def _candidatos_fixos(modo: str, driver, original):
    """Substitui `embedding_candidates` conforme a condição de vocabulário.

    A troca é em `ontologies.growth`, não no extrator: ele importa a função
    DENTRO de `extract_professor_roles`, então um atributo no módulo dele não
    seria visto.
    """
    if modo.startswith("emb"):
        n = int(modo[3:] or 30)
        return lambda texto, drv, top_n=30: original(texto, drv, top_n=n)
    if modo == "nenhum":
        return lambda texto, drv, top_n=30: []
    if modo.startswith("grande"):
        n = int(modo.split(":")[1]) if ":" in modo else 2000
        with driver.session() as s:
            rotulos = [r["l"] for r in s.run(
                "MATCH (o:OntologyClass) WHERE o.label IS NOT NULL "
                "RETURN o.label AS l ORDER BY o.label LIMIT $N", N=n)]
        return lambda texto, drv, top_n=30: list(rotulos)
    if modo in ("controlada", "tudo"):
        # A ontologia INTEIRA no prompt — a alternativa ao embedding. Uma grafia
        # por rótulo (o vocabulário tem «a_b» e «a b»).
        filtro = "AND coalesce(o.grown,false) = false " if modo == "controlada" else ""
        with driver.session() as s:
            vistos, rotulos = set(), []
            for r in s.run("MATCH (o:OntologyClass) WHERE o.label IS NOT NULL " + filtro +
                           "RETURN o.label AS l ORDER BY o.label"):
                chave = r["l"].lower().replace("_", " ").strip()
                if chave and chave not in vistos:
                    vistos.add(chave)
                    rotulos.append(r["l"].replace("_", " "))
        return lambda texto, drv, top_n=30: list(rotulos)
    raise SystemExit("--vocab: use embN | nenhum | grande:N | controlada | tudo")


def _cobertura_vocabulario(driver, conceitos: set[str]) -> tuple[int, int]:
    """(existem no vocabulário, são do vocabulário CONTROLADO).

    Controlado = nó que veio de uma ontologia de verdade (CSO, VIVO), isto é
    `grown = false`; o resto foi crescido das próprias produções. O rótulo é
    procurado nas duas grafias porque o vocabulário tem as duas
    («genetic_algorithms» e «genetic algorithms»).
    """
    if not conceitos:
        return 0, 0
    q = ("UNWIND $C AS c MATCH (o:OntologyClass) "
         "WHERE toLower(o.label) IN [toLower(c), toLower(replace(c,'_',' '))] %s "
         "RETURN count(DISTINCT c) AS n")
    with driver.session() as s:
        existe = s.run(q % "", C=sorted(conceitos)).single()["n"]
        contr = s.run(q % "AND coalesce(o.grown, false) = false",
                      C=sorted(conceitos)).single()["n"]
    return existe, contr


def provedor_de(modelo: str) -> tuple[str, bool]:
    """(provedor, precisa_de_chave) a partir do nome do modelo."""
    # Nome com etiqueta do Ollama («gemma3:4b», «qwen2.5:3b») é LOCAL; sem ela, Gemini e
    # Gemma («gemma-4-31b-it») vão para a API do Gemini.
    if ":" in modelo:
        return ("ollama", False)
    return ("gemini", True) if modelo.startswith(("gemini", "gemma")) else ("ollama", False)


# Variante de prompt para modelos fracos: eles leem «extraia POUCO» ao pé da letra
# e devolvem obras vazias. Pede o conceito CENTRAL primeiro, sempre presente.
_SO_POUCO = ("Para títulos vagos ou genéricos, extraia POUCO "
             "mas correto — nunca invente para preencher. ")
_CENTRAL = ("Para CADA trabalho, o PRIMEIRO item da lista é o conceito CENTRAL — o tema "
            "principal de que o trabalho trata; todo trabalho com título tem um, nunca "
            "deixe a lista vazia. Depois dele, até 4 conceitos secundários (métodos, "
            "domínios de aplicação) só se aparecerem no título/resumo; nunca invente. ")


# «top3»: número FIXO de conceitos, em ordem de importância — tira do modelo a
# decisão de quanto falar (o lite fala de menos, o 2.5-flash de mais).
_TOP3 = ("Para CADA trabalho, liste de 1 a 3 conceitos, em ORDEM de importância (o "
         "primeiro é o tema central); todo trabalho com título tem pelo menos um. ")
# «literal»: conceitos com as palavras do próprio trabalho, sem puxar para a
# ontologia — o mapeamento ao vocabulário fica todo para depois (resolve_or_grow).
_ONTOLOGIA = ("Use os "
              "'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos "
              "canônicos extraídos do título. ")
_LITERAL = ("Use termos técnicos como aparecem no próprio título/resumo (em inglês), "
            "sem trocar por sinônimos de lista. ")
# «conter»: para quem fala DEMAIS e copia a lista (2.5-flash-lite com ontologia grande):
# número fixo como no top3 e a lista só vale quando o próprio texto trata do conceito.
_SO_SE_NO_TEXTO = ("Use um item de 'conceitos_da_ontologia' SÓ se o próprio título/resumo "
                   "tratar dele; senão, use o termo técnico do texto. Não acrescente conceitos "
                   "da lista que o trabalho não menciona. ")
# «fechado» × «aberto»: os dois extremos de quanto o modelo pode sair da ontologia.
_FECHADO = ("Use SOMENTE conceitos da lista 'conceitos_da_ontologia', com a grafia dela; não "
            "crie conceito fora da lista. Se nenhum item servir, devolva o uid com lista vazia []. ")
_ABERTO = ("Ignore qualquer lista: crie os conceitos com os termos técnicos do próprio "
           "trabalho (em inglês); eles serão mapeados ao vocabulário depois. ")
# «separado»: contra o defeito do modelo pequeno que joga os conceitos de todas as obras
# na PRIMEIRA (qwen2.5:0.5b) ou repete a mesma lista em todas (qwen2.5:3b sem lista).
_SEPARADO = ("Cada trabalho é DIFERENTE: dê a CADA um os conceitos do SEU PRÓPRIO título/resumo; "
             "o primeiro item é o tema central DAQUELE trabalho. Nunca ponha num trabalho "
             "conceitos de outro, nunca repita a mesma lista em trabalhos diferentes. ")
VARIANTES = {
    "separado": [(_SO_POUCO, _SEPARADO)],
    "central": [(_SO_POUCO, _CENTRAL)],
    "top3": [(_SO_POUCO, _TOP3)],
    "literal": [(_SO_POUCO, _CENTRAL), (_ONTOLOGIA, _LITERAL)],
    "conter": [(_SO_POUCO, _TOP3), (_ONTOLOGIA, _SO_SE_NO_TEXTO)],
    "fechado": [(_ONTOLOGIA, _FECHADO)],
    "aberto": [(_ONTOLOGIA, _ABERTO)],
}


def ler_prompt(prompt: str) -> tuple[str, dict]:
    """«central+completar+t0.7+pensar:low» → ("central", {completar, temperatura, pensar}).

    Modificadores: `completar` (2ª passagem dirigida), `tX` (temperatura; produção 0,2),
    `pensar:N` (thinkingBudget, para a família 2.5) ou `pensar:low|high` (thinkingLevel, 3.x).
    """
    variante, *extras = prompt.split("+")
    if variante != "padrao" and variante not in VARIANTES:
        raise ValueError("prompt %r: variante desconhecida" % prompt)
    mods: dict = {}
    for e in extras:
        if e == "completar":
            mods["completar"] = True
        elif re.fullmatch(r"t\d+(\.\d+)?", e):
            mods["temperatura"] = float(e[1:])
        elif e == "idcurto":
            # obras viram t1, t2… no prompt (o uid de 16 caracteres é difícil de copiar para
            # modelo pequeno; até o 2.5-flash-lite errou um caractere); traduzido de volta.
            mods["idcurto"] = True
        elif re.fullmatch(r"lote\d+", e):
            mods["lote"] = int(e[4:])         # obras por chamada, só nesta célula
        elif e.startswith("pensar:"):
            v = e.split(":", 1)[1]
            mods["pensar"] = {"thinkingBudget": int(v)} if v.isdigit() else {"thinkingLevel": v}
        else:
            raise ValueError("prompt %r: modificador desconhecido %r" % (prompt, e))
    return variante, mods


# Complemento dirigido (2ª passagem, «gleaning» do GraphRAG, mas guiado por lacuna):
# regra determinística acha O QUE falta em cada obra e a 2ª chamada pede só aquilo.
# Regras fixadas antes de ver dados; só obras com resumo ≥ RESUMO_MIN entram nas 2 e 3.
RESUMO_MIN = 300
FALTA_CENTRAL = "o conceito CENTRAL (o tema principal do trabalho)"
FALTA_SECUNDARIOS = "conceitos secundários: o método/técnica usado e o domínio de aplicação"
FALTA_METODO = "o método, algoritmo ou técnica usado (papel usa_metodo)"
_COMPLETAR = ("SEGUNDA PASSAGEM: cada trabalho traz 'ja_extraido' (o que você já devolveu) e "
              "'falta' (o que ficou faltando). Devolva SOMENTE o que está em 'falta', e só se o "
              "próprio título/resumo disser; não repita nada de 'ja_extraido'; se o texto não "
              "tiver, devolva o uid com lista vazia []. ")


def lacunas(papeis: list[tuple[str, str]], resumo: int) -> list[str]:
    """O que falta numa obra, dado o que voltou [(papel, conceito)] e o tamanho do resumo."""
    if not papeis:
        return [FALTA_CENTRAL]
    if resumo < RESUMO_MIN:
        return []
    if len(papeis) == 1:
        return [FALTA_SECUNDARIOS]
    if not any(p == "usa_metodo" for p, _ in papeis):
        return [FALTA_METODO]
    return []


def _traduzir_ids(texto: str, mapa: dict[str, str]) -> str | None:
    """Troca as chaves curtas (t1, t2…) da resposta pelo uid real. Chave fora do mapa fica
    como veio (vira uid inventado nas métricas). None = resposta sem JSON legível."""
    t = (texto or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\n?", "", t)
        t = re.sub(r"\n?```\s*$", "", t).strip()
    ini = t.find("{")
    if ini == -1:
        return None
    try:
        corpo, _ = json.JSONDecoder().raw_decode(t[ini:])
    except Exception:
        return None
    obras = corpo.get("trabalhos") if isinstance(corpo, dict) else None
    if not isinstance(obras, dict):
        return None
    corpo["trabalhos"] = {mapa.get(str(k).strip(), k): v for k, v in obras.items()}
    return json.dumps(corpo, ensure_ascii=False)


def _variar_prompt(texto_prompt: str, variante: str) -> str:
    if variante == "padrao":
        return texto_prompt
    corpo = json.loads(texto_prompt)
    for velho, novo in VARIANTES[variante]:
        if velho not in corpo["instrucao"]:     # prompt do extrator mudou
            raise RuntimeError("variante %r: trecho a trocar não achado" % variante)
        corpo["instrucao"] = corpo["instrucao"].replace(velho, novo)
    return json.dumps(corpo, ensure_ascii=False)


def _isolar_crescimento(growth, etiqueta: str, driver):
    """Conceitos que a extração CRIA no grafo saem marcados com `experimento` e só são
    vistos pela própria rodada; troca as duas funções de `ontologies.growth` que tocam
    o índice. Devolve a função que desfaz a troca E apaga o que a rodada criou (só os
    nós com a etiqueta dela) — o grafo volta ao estado de produção a cada rodada.

    Sem isso, um experimento grava conceitos crescidos no grafo de PRODUÇÃO, e eles
    passam a ser alvo de casamento (limiar 0,88) para as rodadas seguintes e para a
    busca — condição que muda de uma rodada para outra. Com a marca, cada rodada vê o
    vocabulário de produção (nós sem marca) mais o que ela mesma cresceu, como uma
    execução de produção veria; e a busca pode excluir os marcados.
    """
    consulta_original, ancorar_original = growth._query_nearest_vec, growth._anchor_or_grow

    def _consulta(driver, vec, top_k, threshold, *, so_ontologia=False):
        filtro = " AND coalesce(node.grown, false) = false" if so_ontologia else ""
        q = ("CALL db.index.vector.queryNodes('%s', $k, $e) YIELD node, score "
             "WHERE score >= $t AND (node.experimento IS NULL OR node.experimento = $etq)%s "
             "RETURN node.label AS label, node.ontology AS ontology, score AS score "
             "ORDER BY score DESC LIMIT $lim" % (growth._VECTOR_INDEX, filtro))
        try:
            with driver.session() as s:
                # pede mais vizinhos ao índice: os filtrados não podem esconder os válidos
                return [dict(r) for r in s.run(q, k=top_k * 8, e=vec, t=threshold,
                                               lim=top_k, etq=etiqueta)]
        except Exception:
            return []

    def _ancorar(driver, embedder, label, vec=None):
        if vec is None:
            try:
                vec = embedder.encode(label).tolist()
            except Exception:
                return growth.to_cso_atom(label)
        rows = _consulta(driver, vec, 1, growth.MATCH_THRESHOLD)
        if rows:
            return growth.to_cso_atom(rows[0]["label"])
        try:
            with driver.session() as s:
                # MERGE pelo rótulo + etiqueta: nunca reaproveita (nem marca) um nó de produção
                s.run("MERGE (o:OntologyClass {label: $label, experimento: $etq}) "
                      "ON CREATE SET o.ontology = 'QuemPUC', o.grown = true "
                      "SET o.embedding = $vec", label=label.lower(), vec=vec, etq=etiqueta)
        except Exception:
            pass
        return growth.to_cso_atom(label)

    growth._query_nearest_vec, growth._anchor_or_grow = _consulta, _ancorar

    def desfazer(apagar: bool = True) -> int:
        growth._query_nearest_vec, growth._anchor_or_grow = consulta_original, ancorar_original
        if not apagar:
            return 0
        with driver.session() as s:
            return s.run("MATCH (o:OntologyClass {experimento: $etq}) WITH o, o.label AS l "
                         "DETACH DELETE o RETURN count(l) AS n", etq=etiqueta).single()["n"]
    return desfazer


def rodar(modelo: str, dados: list[dict], driver, *, vocab: str, texto: str,
          lote: int, provider: str, api_key: str, prompt: str = "padrao",
          guardar_linhas: bool = False, apagar_crescidos: bool = True) -> dict:
    from app.instances import academic_role_extractor as ex
    from ontologies import growth

    # «central+completar+t0.7» = variante + modificadores (ver ler_prompt).
    variante, mods = ler_prompt(prompt)
    lote = mods.get("lote", lote)
    os.environ["KOA_ENRICH_BATCH"] = str(lote)
    # Etiqueta por rodada; o cache de processo do crescimento é zerado para que uma
    # célula não herde o mapeamento da anterior (mesma condição de partida para todas).
    etiqueta = "artigo:%s:%s:%s:%s" % (modelo, prompt, vocab, time.strftime("%Y%m%dT%H%M%S"))
    with growth._ATOM_CACHE_LOCK:
        growth._ATOM_CACHE.clear()
    desfazer_crescimento = _isolar_crescimento(growth, etiqueta, driver)
    original = growth.embedding_candidates
    growth.embedding_candidates = _candidatos_fixos(vocab, driver, original)

    # Quanto texto REALMENTE foi enviado: é o eixo da tabela de limites, e não
    # dá para deduzir do lote (resumo varia, vocabulário varia).
    tamanhos: list[int] = []
    exemplos: list[str] = []
    prompt_original = ex._build_prompt

    # O extrator corta o resumo em 1.200 caracteres; para medir texto MAIOR (ou
    # menor) o corte é refeito aqui, sobre os trabalhos que vão para o prompt.
    corte = None if not texto.startswith("resumo:") else texto.split(":")[1]
    complemento: dict[str, dict] = {}       # uid → {ja_extraido, falta}; vazio na 1ª passagem
    integrais = {o["uid"]: o.get("abstract") or "" for d in dados for o in d["obras"]}
    mapa_ids: dict[str, str] = {}           # «t1» → uid real, da chamada em curso (idcurto)

    def _espiao(*a, **k):
        if corte is not None:
            trabalhos = a[3] if len(a) > 3 else k["trabalhos"]
            for t in trabalhos:
                inteiro = integrais.get(t["uid"], "")
                if inteiro:
                    t["resumo"] = inteiro if corte == "integral" else inteiro[:int(corte)]
        texto_prompt = _variar_prompt(prompt_original(*a, **k), variante)
        if complemento:
            corpo = json.loads(texto_prompt)
            for t in corpo["trabalhos"]:
                t.update(complemento.get(t["uid"], {}))
            corpo["instrucao"] = _COMPLETAR + corpo["instrucao"]
            texto_prompt = json.dumps(corpo, ensure_ascii=False)
        if mods.get("idcurto"):
            corpo = json.loads(texto_prompt)
            mapa_ids.clear()
            for i, t in enumerate(corpo["trabalhos"], 1):
                mapa_ids["t%d" % i] = t["uid"]
                t["uid"] = "t%d" % i
            texto_prompt = json.dumps(corpo, ensure_ascii=False)
        tamanhos.append(len(texto_prompt))
        if not exemplos or (complemento and len(exemplos) == 1):
            exemplos.append(texto_prompt)   # o prompt LITERAL da 1ª chamada de cada passagem
        return texto_prompt

    ex._build_prompt = _espiao
    ex.reset_unmapped()

    # Tokens REAIS cobrados (usageMetadata do Gemini), para o custo em US$: o
    # koa-framework chama a API por httpx e descarta esse bloco.
    from koa.features.answer_enhancer import service as svc
    uso = {"entrada": 0, "saida": 0, "raciocinio": 0}
    post_original = svc.httpx.post

    # Ollama: o koa-framework lê OLLAMA_URL a cada chamada; o experimento aponta para a
    # máquina com GPU (OLLAMA_EXPERIMENTO_URL) sem mudar a produção. E o koa não define
    # num_ctx — o padrão do Ollama (4k) cortaria em silêncio o prompt de um lote de 80
    # obras; o experimento pede OLLAMA_NUM_CTX (16k).
    if provider == "ollama" and os.environ.get("OLLAMA_EXPERIMENTO_URL"):
        os.environ["OLLAMA_URL"] = os.environ["OLLAMA_EXPERIMENTO_URL"]
    num_ctx = int(os.environ.get("OLLAMA_NUM_CTX", "16384"))

    def _post(*a, **k):
        opcoes = (k.get("json") or {}).get("options")
        if opcoes is not None:          # chamada ao Ollama
            opcoes["num_ctx"] = num_ctx
            # SÓ GPU: todas as camadas na placa. Modelo que não cabe deve FALHAR, nunca
            # descer para a CPU (trava a máquina; regra da autora). O pré-voo
            # (ollama_preflight.sh) já descarta o modelo/contexto que não cabe.
            opcoes["num_gpu"] = 999
            # O koa chama o Ollama sem tempo limite; uma GPU travada seguraria a fila para
            # sempre (aconteceu: GTX 980 Ti, 24/10). 10 min por chamada, depois desiste.
            k["timeout"] = float(os.environ.get("OLLAMA_TIMEOUT", "600"))
            # Modelo minúsculo (qwen2.5:0.5b) entra em repetição e escreve até estourar o
            # contexto/tempo. Teto de saída: a resposta de um lote de 40 obras cabe folgada.
            opcoes.setdefault("num_predict", int(os.environ.get("OLLAMA_NUM_PREDICT", "4096")))
            if "temperatura" in mods:
                opcoes["temperature"] = mods["temperatura"]
            # Modelo local que raciocina (gemma4:e4b) gasta o teto de saída pensando e devolve
            # a resposta VAZIA; «pensar:minimal» desliga o raciocínio no Ollama (think=false).
            if mods.get("pensar") in ({"thinkingLevel": "minimal"}, {"thinkingBudget": 0}):
                k["json"]["think"] = False
        cfg = (k.get("json") or {}).get("generationConfig")
        if cfg is not None:             # só a chamada do Gemini; o resto passa intocado
            if "temperatura" in mods:
                cfg["temperature"] = mods["temperatura"]
            if "pensar" in mods:
                cfg["thinkingConfig"] = mods["pensar"]
        # Erro passageiro (429 / 5xx; o Gemma 31b dá 500 intermitente) derrubaria o lote
        # inteiro de um professor: até 4 tentativas com espera crescente.
        for tentativa in range(4):
            resp = post_original(*a, **k)
            if resp.status_code not in (429, 500, 502, 503, 504):
                break
            time.sleep(5 * (tentativa + 1))
        try:
            corpo = resp.json()
        except Exception:
            return resp
        # Gemma (e qualquer modelo que devolva o raciocínio como PARTES marcadas
        # `thought`) põe o raciocínio em parts[0]; o koa-framework lê só parts[0] e
        # receberia o raciocínio em vez do JSON. Deixa só as partes de resposta.
        partes = (((corpo.get("candidates") or [{}])[0].get("content") or {}).get("parts") or [])
        if any(p.get("thought") for p in partes):
            resposta = "".join(p.get("text", "") for p in partes if not p.get("thought"))
            corpo["candidates"][0]["content"]["parts"] = [{"text": resposta}]
            resp = svc.httpx.Response(resp.status_code, json=corpo, request=resp.request)
        if mapa_ids:                    # idcurto: t1, t2… de volta para o uid real
            gemini = bool(corpo.get("candidates"))
            texto_resp = (corpo["candidates"][0]["content"]["parts"][0].get("text", "")
                          if gemini else corpo.get("response", ""))
            novo = _traduzir_ids(texto_resp, mapa_ids)
            if novo is not None:
                if gemini:
                    corpo["candidates"][0]["content"]["parts"][0]["text"] = novo
                else:
                    corpo["response"] = novo
                resp = svc.httpx.Response(resp.status_code, json=corpo, request=resp.request)
        try:
            if "prompt_eval_count" in corpo:     # Ollama
                uso["entrada"] += int(corpo.get("prompt_eval_count") or 0)
                uso["saida"] += int(corpo.get("eval_count") or 0)
            u = corpo.get("usageMetadata") or {}
            uso["entrada"] += int(u.get("promptTokenCount") or 0)
            uso["saida"] += int(u.get("candidatesTokenCount") or 0)
            uso["raciocinio"] += int(u.get("thoughtsTokenCount") or 0)
        except Exception:
            pass
        return resp

    svc.httpx.post = _post

    pares, fatos, enviadas, t0 = set(), 0, 0, time.time()
    distintas = {o["uid"] for d in dados for o in d["obras"]}
    linhas_brutas: list[str] = []
    uids_recebidos: set[str] = set()
    papeis_por_uid: dict[str, list[tuple[str, str]]] = {}

    def passagem(lista: list[dict]) -> tuple[int, int]:
        """Extrai cada professor da lista; devolve (obras enviadas, fatos novos)."""
        nonlocal fatos
        n_env, novos = 0, 0
        for item in lista:
            obras = []
            for o in item["obras"]:
                r = {"uid": o["uid"], "titulo": o["titulo"]}
                if texto != "titulo" and o.get("abstract"):
                    r["abstract"] = o["abstract"]
                obras.append(r)
            n_env += len(obras)
            try:
                linhas = ex.extract_professor_roles(
                    item["professor"], obras, driver,
                    provider=provider, api_key=api_key, model=modelo)
            except Exception as exc:                      # modelo indisponível/recusa
                print("    ! %s: %s" % (item["professor"][:28], str(exc)[:70]), flush=True)
                continue
            linhas_brutas.extend(linhas)
            for ln in linhas:
                m = LINHA.match(ln)
                if m:
                    fatos += 1
                    uids_recebidos.add(m.group(2))
                    if (m.group(2), m.group(3)) not in pares:
                        novos += 1
                    pares.add((m.group(2), m.group(3)))
                    papeis_por_uid.setdefault(m.group(2), []).append((m.group(1), m.group(3)))
        return n_env, novos

    enviadas, _ = passagem(dados)
    uso_1a = dict(uso)
    segunda = None
    if mods.get("completar"):
        # Uma obra em coautoria vai só com o 1º professor que a tem (não paga duas vezes).
        vistos, lista2 = set(), []
        for item in dados:
            obras2 = []
            for o in item["obras"]:
                if o["uid"] in vistos:
                    continue
                vistos.add(o["uid"])
                resumo = len(o.get("abstract") or "") if texto != "titulo" else 0
                falta = lacunas(papeis_por_uid.get(o["uid"], []), resumo)
                if falta:
                    complemento[o["uid"]] = {
                        "ja_extraido": sorted({c for _, c in papeis_por_uid.get(o["uid"], [])}),
                        "falta": falta}
                    obras2.append(o)
            if obras2:
                lista2.append({"professor": item["professor"], "obras": obras2})
        motivos: dict[str, int] = {}
        for c in complemento.values():
            for f in c["falta"]:
                motivos[f] = motivos.get(f, 0) + 1
        cobertas_antes = len(uids_recebidos)
        n2, novos2 = passagem(lista2)
        segunda = {"obras_reenviadas": n2, "pares_novos": novos2, "motivos": motivos,
                   "obras_ganhas": len(uids_recebidos) - cobertas_antes,
                   "tokens_entrada": uso["entrada"] - uso_1a["entrada"],
                   "tokens_saida": uso["saida"] - uso_1a["saida"],
                   "tokens_raciocinio": uso["raciocinio"] - uso_1a["raciocinio"]}
        complemento.clear()
    growth.embedding_candidates = original
    # KB variante (fim a fim): os crescidos FICAM, marcados, para a busca sobre ela
    # os enxergar; quem roda a bateria apaga depois (kb_variante.py --apagar ETIQUETA).
    crescidos = desfazer_crescimento(apagar_crescidos)
    ex._build_prompt = prompt_original
    svc.httpx.post = post_original

    nao_mapeados = ex.unmapped_knowledge() or {}
    conceitos = {c for _, c in pares}
    no_vocab, controlados = _cobertura_vocabulario(driver, conceitos)
    return {
        "modelo": modelo, "vocab": vocab, "texto": texto, "lote": lote,
        "prompt": prompt, "obras_enviadas": enviadas, "obras_com_fato": len(uids_recebidos & distintas),
        "obras_distintas": len(distintas),
        # Só uids ENVIADOS contam: o modelo às vezes devolve um uid que não estava no lote.
        "cobertura": round(len(uids_recebidos & distintas) / len(distintas), 3) if distintas else 0.0,
        "uids_inventados": sorted(uids_recebidos - distintas),
        "fatos": fatos, "conceitos": len(conceitos),
        "no_vocab": no_vocab, "controlados": controlados,
        "pct_controlado": round(controlados / len(conceitos), 3) if conceitos else 0.0,
        "papel_fora": sum(len(v) for v in nao_mapeados.values()) if isinstance(nao_mapeados, dict) else 0,
        "chamadas": len(tamanhos),
        "prompt_chars_med": int(sum(tamanhos) / len(tamanhos)) if tamanhos else 0,
        "prompt_chars_max": max(tamanhos) if tamanhos else 0,
        "tokens_est_max": round(max(tamanhos) / 4) if tamanhos else 0,
        "segundos": round(time.time() - t0, 1),
        "tokens_entrada": uso["entrada"], "tokens_saida": uso["saida"],
        "tokens_raciocinio": uso["raciocinio"],
        "completar": segunda,
        "etiqueta_crescimento": etiqueta, "crescidos_apagados": crescidos,
        "instrucao": json.loads(exemplos[0])["instrucao"] if exemplos else "",
        "_prompt_exemplo": exemplos[0] if exemplos else "",
        "_prompt_exemplo_completar": exemplos[1] if len(exemplos) > 1 else "",
        "_pares": sorted("%s|%s" % p for p in pares),
        "_tam": {o["uid"]: len(o.get("abstract") or "") for d in dados for o in d["obras"]},
        "_linhas": linhas_brutas if guardar_linhas else [],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelos", default=REF_PADRAO)
    ap.add_argument("--amostra", type=int, default=6)
    ap.add_argument("--max-obras", type=int, default=40)
    ap.add_argument("--area", default="Ciência da Computação")
    ap.add_argument("--vocab", default="emb30")
    ap.add_argument("--texto", default="titulo+resumo",
                    help="titulo | titulo+resumo (corte do extrator, 1200) | resumo:N | resumo:integral")
    ap.add_argument("--lote", type=int, default=80)
    ap.add_argument("--ref", default=REF_PADRAO)
    ap.add_argument("--saida", default="/tmp/modelos_extracao.json")
    ap.add_argument("--so-com-resumo", action="store_true")
    ap.add_argument("--resumo-min", type=int, default=0)
    ap.add_argument("--min-obras", type=int, default=10)
    ap.add_argument("--prompt", default="padrao",
                    help="variante[+completar][+tX][+pensar:N|low|high] — ver ler_prompt")
    a = ap.parse_args()

    from configuracao import chaves_gemini
    chave_gemini = chaves_gemini()[0]
    driver = _driver()
    dados = amostra(driver, a.amostra, a.max_obras, a.area, so_resumo=a.so_com_resumo,
                    resumo_min=a.resumo_min, min_obras=a.min_obras)
    total = sum(len(d["obras"]) for d in dados)
    print("amostra: %d professores, %d obras | vocab=%s texto=%s lote=%d"
          % (len(dados), total, a.vocab, a.texto, a.lote), flush=True)

    linhas, ref_pares = [], None
    for modelo in [m.strip() for m in a.modelos.split(",") if m.strip()]:
        print("  → %s" % modelo, flush=True)
        prov, precisa_chave = provedor_de(modelo)
        r = rodar(modelo, dados, driver, vocab=a.vocab, texto=a.texto, lote=a.lote,
                  provider=prov, api_key=chave_gemini if precisa_chave else "",
                  prompt=a.prompt)
        # Só a PRIMEIRA execução do modelo de referência vira referência — com o
        # mesmo modelo repetido (piso de ruído), cada execução se comparava a si mesma.
        if modelo == a.ref and ref_pares is None:
            ref_pares = set(r["_pares"])
        if ref_pares is not None:
            p = set(r["_pares"])
            uni = len(ref_pares | p)
            r["jaccard_ref"] = round(len(ref_pares & p) / uni, 3) if uni else 0.0
        linhas.append(r)
        print("    fatos=%-5d conceitos=%-4d controlados=%-4d (%.0f%%) cobertura=%.2f papel_fora=%-3d %.0fs%s"
              % (r["fatos"], r["conceitos"], r["controlados"], 100 * r["pct_controlado"],
                 r["cobertura"], r["papel_fora"], r["segundos"],
                 "  jaccard=%.2f" % r["jaccard_ref"] if "jaccard_ref" in r else ""), flush=True)
        json.dump({"gerado_em": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "amostra": {"professores": len(dados), "obras": total,
                               "area": a.area, "max_obras": a.max_obras},
                   "condicao": {"vocab": a.vocab, "texto": a.texto, "lote": a.lote},
                   "resultados": linhas}, open(a.saida, "w"), ensure_ascii=False, indent=1)

    print("\n%-24s %6s %9s %11s %9s %8s %7s %6s" %
          ("modelo", "fatos", "conceitos", "controlados", "cobertura", "tok_máx", "jaccard", "seg"))
    for r in linhas:
        print("%-24s %6d %9d %5d (%3.0f%%) %9.2f %8d %7s %6.0f"
              % (r["modelo"][:24], r["fatos"], r["conceitos"], r["controlados"],
                 100 * r["pct_controlado"], r["cobertura"], r["tokens_est_max"],
                 ("%.2f" % r["jaccard_ref"]) if "jaccard_ref" in r else "—", r["segundos"]))
    print("SALVO:", a.saida)
    driver.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
