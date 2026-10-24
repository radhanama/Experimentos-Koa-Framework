"""Academic role-relation extraction logic for QuemPUC.

Pure functions called by ``ExtractAcademicRolesJob`` — the pipeline job that
stores the resulting Prolog facts in ``box.artifacts['academic_role_relations']``.
There is no framework callback: extraction is a first-class pipeline step whose
output lives in the box, and downstream (final-KB consolidation) reads the data,
not a function.

Two extractors:
  • ``extract_professor_roles`` — a professor's productions, in ONE LLM call over
    the whole corpus anchored to their research domain (área + especialidades +
    titles). A vague title by a database professor yields database concepts, not
    finite-element noise. Emits typed role facts (``has_subject_area`` — VIVO's
    generic «is about» — / ``usa_metodo`` / ``aplica_em`` / ``propoe`` / ``avalia``
    / ``estende``) keyed on the
    production uid so they join ``autor/3``.
  • ``extract_concepts_from_text`` — a single text (e.g. a discipline's name +
    ementa) → ``[{conceito, papel}, ...]``; the job turns discipline concepts
    into the facts of the evidence channel declared for them in the ontology.

Concepts come from the ontology embeddings (CSO); roles come from the
LLM-discovered vocabulary (``semantic_roles``). Nothing domain-specific is
hardcoded — what to extract is defined by the ontologies, embeddings, competency
questions and user information needs.
"""
from __future__ import annotations

import json
import logging
import os
import re
from typing import Any
from configuracao import lote_enriquecimento
from app.instances.concept_normalize import to_cso_atom

logger = logging.getLogger(__name__)


def _clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


# ── Unmapped knowledge (tese, Alg. 7: ValidateVocabulary → AttachUnmappedKnowledge)
# Papéis que a LLM propôs e a ontologia não declara NÃO entram na KB — mas não
# são jogados fora: ficam aqui, com exemplos, como fila de curadoria da .ttl.
_UNMAPPED_ROLES: dict[str, dict] = {}


def reset_unmapped() -> None:
    _UNMAPPED_ROLES.clear()
    try:
        from ontologies.growth import reset_grown
        reset_grown()
    except Exception:
        pass


def _record_unmapped_role(raw_role: str, concept: str, origem: str) -> None:
    from app.instances.semantic_roles import to_atom
    atom = to_atom(raw_role)
    if not atom:
        return
    entry = _UNMAPPED_ROLES.setdefault(atom, {"n": 0, "exemplos": []})
    entry["n"] += 1
    if len(entry["exemplos"]) < 5:
        entry["exemplos"].append({"conceito": concept, "origem": origem})


def unmapped_knowledge() -> dict:
    """What the extraction saw and the ontology does not declare."""
    try:
        from ontologies.growth import grown_concepts
        crescidos = grown_concepts()
    except Exception:
        crescidos = {}
    return {
        "papeis_fora_da_ontologia": dict(sorted(_UNMAPPED_ROLES.items(), key=lambda kv: -kv[1]["n"])),
        "conceitos_crescidos": dict(sorted(crescidos.items())),
    }


def _sanitise_role(raw: str, vocab_names: set[str] | None = None) -> str | None:
    """LLM role string → the declared role name (delegates to semantic_roles);
    with a vocabulary, tolerant to the ontology spelling of a reused term."""
    from app.instances.semantic_roles import canonical, to_atom
    return canonical(raw, vocab_names) if vocab_names else to_atom(raw)


def ancorar_ou_traduzir(labels: list[str], driver, *, provider: str, api_key: str,
                        model: str) -> dict[str, str]:
    """{rótulo original: átomo}. Ordem: (1) casa no vocabulário CONTROLADO (CSO e
    demais ontologias, nunca um nó crescido); (2) o que sobrou passa UMA vez
    pela LLM para a forma canônica em inglês — a CSO é em inglês, e a extração
    devolve muito rótulo em português; (3) a forma em inglês tenta de novo o
    vocabulário controlado; (4) só então casa em crescidos ou cresce, já em
    inglês. Antes, o passo (1) aceitava crescidos: um rótulo PT caía num
    crescido PT antigo e nunca chegava à tradução (92% de átomos fora da CSO)."""
    from ontologies.growth import match_concepts, resolve_or_grow_concepts
    from koa.factories import get_answer_enhancer_service
    labels = [l for l in dict.fromkeys(labels) if l]
    if not labels:
        return {}
    casados = match_concepts(labels, driver, so_ontologia=True)
    saida = {l: a for l, a in casados.items() if a}
    pend = [l for l in labels if not casados.get(l)]
    if not pend:
        return saida
    traducao: dict[str, str] = {}
    try:
        prompt = json.dumps({
            "instruction": (
                "Para cada rótulo de conceito de pesquisa abaixo (podem estar em português), "
                "dê a forma CANÔNICA em inglês como aparece em taxonomias de computação "
                "(Computer Science Ontology): minúsculas, curta, sem artigos, genérica — "
                "ex.: 'análise de sentimentos' → 'sentiment analysis'; 'api do twitter' → 'twitter'. "
                "Mantenha nomes próprios/siglas. Retorne SOMENTE JSON: {\"traducoes\": {\"<rotulo>\": \"<english>\"}}."
            ),
            "rotulos": pend,
        }, ensure_ascii=False)
        payload, _m = get_answer_enhancer_service().generate_json(
            provider=provider, api_key=api_key, preferred_model=model, prompt=prompt)
        parsed = json.loads(payload)
        for k, v in (parsed.get("traducoes") or {}).items():
            k2, v2 = _clean(k), _clean(v)
            if k2 in pend and v2:
                traducao[k2] = v2
    except Exception as exc:
        logger.warning("ancorar_ou_traduzir: tradução falhou (%s) — segue em português", exc)
    # (3) the English forms against the controlled vocabulary; (4) the rest may
    # match a grown node or grow (in English).
    en_labels = [traducao.get(l, l) for l in pend]
    en_casados = match_concepts(en_labels, driver, so_ontologia=True)
    restantes = [en for en in en_labels if not en_casados.get(en)]
    resolvidos = resolve_or_grow_concepts(restantes, driver) if restantes else {}
    for l, en in zip(pend, en_labels):
        atom = en_casados.get(en) or resolvidos.get(en) or to_cso_atom(en)
        if atom:
            saida[l] = atom
    return saida


def _looks_like_concept(label: str) -> bool:
    """Light structural noise guard: a research concept is 1–6 words, has
    letters, and isn't a lone token/identifier."""
    label = (label or "").strip()
    if not label or len(label) < 3:
        return False
    words = label.split()
    if not (1 <= len(words) <= 6):
        return False
    return any(ch.isalpha() for ch in label)


def _chunks(seq: list, n: int):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


# ── Single-text extraction (disciplines: name + ementa) ──────────────────────

def extract_concepts_from_text(text: str, driver, *, provider: str, api_key: str,
                               model: str) -> list[dict[str, str]]:
    """Ontology-guided concept-role extraction from one free text.

    CONCEPTS come from CSO (embedding-index candidates); ROLES from the
    discovered vocabulary. Returns ``[{"conceito": <cso_atom>, "papel": str}, ...]``.
    The caller turns these into the facts of the record's evidence channel (ontology).
    """
    full_text = _clean(text)
    if not full_text or driver is None:
        return []

    from ontologies.growth import embedding_candidates
    from app.instances import semantic_roles
    from koa.factories import get_answer_enhancer_service

    candidates = embedding_candidates(full_text, driver, top_n=20)
    cand_set = {c.lower() for c in candidates}

    vocab_roles = semantic_roles.load_roles()
    vocab_names = set(semantic_roles.role_names(vocab_roles))
    roles_block = semantic_roles.roles_prompt_block(vocab_roles)

    prompt = json.dumps(
        {
            "instruction": (
                "Para cada conceito/método/domínio relevante neste trabalho, indique o PAPEL que "
                "ele desempenha. O papel deve ser um VERBO curto em snake_case com no máximo 3 palavras. "
                + (roles_block + "\n" if roles_block else "") +
                "IMPORTANTE: o campo 'papel' deve ser apenas o nome do predicado, NUNCA uma frase. "
                "(1) Para cada item de 'conceitos_da_ontologia' RELEVANTE, dê o papel (omita irrelevantes). "
                "(2) Adicione conceitos de pesquisa do texto que NÃO estejam na lista — genéricos, "
                "canônicos, em inglês. Nunca inclua nomes de sistemas, produtos ou siglas próprias. "
                "Retorne SOMENTE JSON: {\"conceitos\":[{\"conceito\":\"...\",\"papel\":\"...\"}]}."
            ),
            "conceitos_da_ontologia": candidates,
            "texto": full_text,
        },
        ensure_ascii=False,
    )

    try:
        payload, _model = get_answer_enhancer_service().generate_json(
            provider=provider, api_key=api_key, preferred_model=model, prompt=prompt,
        )
        parsed = json.loads(payload)
        from app.instances.semantic_roles import to_atom as _to_atom

        # Primeiro filtra papel/forma; depois resolve TODOS os conceitos novos
        # de uma vez (embedding em lote), em vez de um round-trip por conceito.
        validos: list[tuple[str, str]] = []      # (label, papel)
        a_resolver: list[str] = []
        for item in parsed.get("conceitos", []):
            label = _clean(item.get("conceito", ""))
            papel = _sanitise_role(str(item.get("papel", "")), vocab_names)
            if papel is None or papel not in vocab_names:
                if label:
                    _record_unmapped_role(str(item.get("papel", "")), label, full_text[:80])
                continue
            if _to_atom(label) in vocab_names:   # é nome de papel, não conceito
                continue
            if not _looks_like_concept(label):
                continue
            validos.append((label, papel))
            if label.lower() not in cand_set:
                a_resolver.append(label)

        resolvidos = ancorar_ou_traduzir(a_resolver, driver, provider=provider,
                                         api_key=api_key, model=model) if a_resolver else {}

        accepted: list[dict[str, str]] = []
        seen: set[str] = set()
        for label, papel in validos:
            atom = (to_cso_atom(label) if label.lower() in cand_set
                    else resolvidos.get(label, to_cso_atom(label)))
            if not atom or atom in seen:
                continue
            seen.add(atom)
            accepted.append({"conceito": atom, "papel": papel})
        return accepted
    except Exception:
        return []


# ── Per-professor extraction (productions) ───────────────────────────────────

def _build_prompt(prof_name: str, domain_terms: list[str], candidates: list[str],
                  trabalhos: list[dict], roles_block: str) -> str:
    return json.dumps(
        {
            "instrucao": (
                f"O professor '{prof_name}' atua em: "
                f"{', '.join(domain_terms) or 'Ciência da Computação'}. "
                f"Há {len(trabalhos)} trabalhos. Para CADA UM, liste os conceitos/métodos/"
                "domínios relevantes e o PAPEL de cada um (verbo curto em snake_case, no máximo "
                "3 palavras). Mesmo passados juntos, cada trabalho é INDEPENDENTE — extraia as "
                "informações de cada artigo separadamente, pelo seu próprio título/resumo. "
                + (roles_block + " " if roles_block else "")
                + "REGRA CRÍTICA: os conceitos devem ser COERENTES com a área de atuação do "
                "professor informada acima — rejeite conceitos de domínios não relacionados a "
                "ela, a menos que o título seja explicitamente sobre isso. Use os "
                "'conceitos_da_ontologia' quando forem pertinentes; pode adicionar conceitos "
                "canônicos extraídos do título. Para títulos vagos ou genéricos, extraia POUCO "
                "mas correto — nunca invente para preencher. O campo 'papel' é apenas o nome do predicado. "
                f"O JSON de saída DEVE conter uma chave para CADA um dos {len(trabalhos)} uids "
                "listados em 'trabalhos', sem omitir nenhum; se um trabalho não tiver conceitos "
                "extraíveis, inclua o uid com lista vazia []. "
                "Retorne SOMENTE JSON (sem texto antes/depois, sem markdown) no formato: "
                "{\"trabalhos\": {\"<uid>\": [{\"conceito\":\"...\",\"papel\":\"...\"}]}}"
            ),
            "conceitos_da_ontologia": candidates,
            "trabalhos": trabalhos,
        },
        ensure_ascii=False,
    )


def _parse_works(payload: str) -> dict[str, list[dict]]:
    """Tolerant parse of the per-uid concept map from the LLM JSON.

    Robust to markdown fences and trailing junk after the JSON ("Extra data"):
    strips ```fences```, locates the first ``{``, and uses ``raw_decode`` to read
    the first JSON object while ignoring anything after it.
    """
    text = (payload or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```\s*$", "", text).strip()
    start = text.find("{")
    if start == -1:
        return {}
    try:
        parsed, _end = json.JSONDecoder().raw_decode(text[start:])
    except Exception:
        try:
            parsed = json.loads(text[start:])
        except Exception:
            return {}
    if not isinstance(parsed, dict):
        return {}
    works = parsed.get("trabalhos") or parsed.get("works") or parsed
    if isinstance(works, list):
        works = {
            str(w.get("uid")): (w.get("conceitos") or w.get("conceitos_papeis") or [])
            for w in works if isinstance(w, dict) and w.get("uid")
        }
    return works if isinstance(works, dict) else {}


def extract_professor_roles(prof_name: str, prods: list[dict], driver, *,
                            provider: str, api_key: str, model: str,
                            biografia: str = "") -> list[str]:
    """Domain-anchored role facts for ONE professor's productions, in one call.

    Sees the whole corpus + área/especialidades (from the Neo4j repository), so
    concepts stay in the professor's field; facts are emitted per production uid
    (join autor/3). ``KOA_ENRICH_BATCH`` caps productions per call (safety against
    context overflow on very prolific authors). Returns raw Prolog lines —
    consolidation/de-dup is a later step (prolog_kb_repair).
    """
    if driver is None or not prods:
        return []

    from ontologies.growth import embedding_candidates
    from ontologies.prolog_exporter import build_production_role_relations
    from app.instances import semantic_roles
    from app.repositories.neo4j_record_repository import fetch_professor_domain
    from koa.factories import get_answer_enhancer_service

    max_per_call = lote_enriquecimento()
    vocab = semantic_roles.load_roles()
    vocab_names = set(semantic_roles.role_names(vocab))
    roles_block = semantic_roles.roles_prompt_block(vocab)
    enhancer = get_answer_enhancer_service()

    by_uid: dict[str, dict] = {}
    for r in prods:
        uid = _clean(r.get("uid"))
        if uid and uid not in by_uid:
            by_uid[uid] = r
    prods = list(by_uid.values())
    if not prods:
        return []

    # Professor's research domain — owned by the Neo4j repository.
    profile = fetch_professor_domain(driver, prof_name)
    domain_terms = (profile.get("especialidades") or []) + (profile.get("areas") or [])

    # Domain-scoped candidate vocabulary: embed the professor's domain + all of
    # their titles so the CSO candidates are anchored to their field.
    # A biografia entra na ancoragem do vocabulário: é prosa do próprio docente
    # sobre o que faz, e aproxima os candidatos de embedding do campo real —
    # títulos sozinhos são telegráficos demais para quem publica pouco.
    combined = " . ".join(
        [prof_name] + domain_terms + ([_clean(biografia)] if biografia else [])
        + [_clean(r.get("titulo")) for r in prods]
    )[:6000]
    candidates = embedding_candidates(combined, driver, top_n=30)

    from ontologies.growth import resolve_or_grow_concepts

    # Coleta os conceitos de TODAS as produções primeiro, resolve num lote só e
    # deixa no cache. Antes, build_production_role_relations resolvia conceito a
    # conceito, produção a produção — milhares de batchEmbedContents de UM texto
    # cada, em série (o gargalo real: ~0,32s de rede por lote). Pré-resolver por
    # professor troca isso por poucas chamadas de lote grande.
    _works_por_batch: list[dict] = []
    all_lines: list[str] = []
    for batch in _chunks(prods, max_per_call):
        trabalhos = []
        for r in batch:
            uid = _clean(r.get("uid"))
            if not uid:
                continue
            item = {"uid": uid, "titulo": _clean(r.get("titulo"))}
            resumo = _clean(r.get("abstract"))
            if resumo:
                item["resumo"] = resumo[:1200]
            trabalhos.append(item)
        if not trabalhos:
            continue
        prompt = _build_prompt(prof_name, domain_terms, candidates, trabalhos, roles_block)
        try:
            payload, _m = enhancer.generate_json(
                provider=provider, api_key=api_key, preferred_model=model, prompt=prompt,
            )
            works = _parse_works(payload)
            for uid, rels in works.items():
                norm = []
                for it in (rels or []):
                    if not isinstance(it, dict):
                        continue
                    c = _clean(it.get("conceito"))
                    # Strict: the role must be one the ontology declares; anything
                    # else is unmapped knowledge (kept for curation, not for the KB).
                    p = _sanitise_role(_clean(it.get("papel")), vocab_names)
                    if c and p and p in vocab_names:
                        norm.append({"conceito": c, "papel": p})
                    elif c:
                        _record_unmapped_role(_clean(it.get("papel")), c, str(uid))
                if norm:
                    _works_por_batch.append({"uid": str(uid), "norm": norm})
        except Exception as exc:
            logger.warning("extract_professor_roles: falha em %s (%d trabalhos): %s",
                           prof_name, len(trabalhos), exc)

    # Um lote só com TODOS os conceitos do professor — popula o cache de átomos
    # antes de montar os fatos. As chamadas seguintes de anchor_concept_atom
    # (dentro de build_production_role_relations) acham tudo no cache.
    todos_conceitos = [it["conceito"] for w in _works_por_batch for it in w["norm"]]
    atomos = ancorar_ou_traduzir(todos_conceitos, driver, provider=provider,
                                 api_key=api_key, model=model) if todos_conceitos else {}
    for w in _works_por_batch:
        # the role facts carry the anchored (English) atom, not the raw label
        norm = [{"conceito": atomos.get(it["conceito"], it["conceito"]), "papel": it["papel"]}
                for it in w["norm"]]
        all_lines.extend(
            build_production_role_relations(w["uid"], norm, driver=driver)
        )

    logger.info("extract_professor_roles: %s → %d produções, %d linhas",
                prof_name, len(prods), len([l for l in all_lines if l and l[0].islower()]))
    return all_lines
