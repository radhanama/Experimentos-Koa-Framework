"""Drivers that replay the top-level (procedural) code of notebooks 3, 4, 5 and 6.

The functions, classes and prompts come verbatim from the notebooks (``_nbN_verbatim.py``);
what lives here is the notebooks' batch/glue code with Colab paths replaced by parameters,
kept statement-for-statement where the notebook had top-level code (nb5 cells 7–16, nb6 cells
5 and 9–12). Divergences from the notebooks are opt-in via :class:`PromptModifiers`.
"""
from __future__ import annotations

import datetime
import json
import os
import re
from pathlib import Path
from typing import Any

from koa.notebook_port.compat import load_verbatim
from koa.notebook_port.llm import LlmClient
from koa.notebook_port.modifiers import (
    INDEPENDENT_NB3,
    INDEPENDENT_NB4,
    PromptModifiers,
    apply_example,
    drop_candidate_lists,
    only_candidate_lists,
    split_paragraph_chunks,
)
from koa.notebook_port.prompt_guides import CONTINUATION_WITH_SOURCE, GUIDES

# ----------------------------------------------------------------------------------------
# Notebook 3 — Onboarding from Bootstrap: contract .txt + frozen TBox + example → ABox (.pl)
# ----------------------------------------------------------------------------------------


def nb3_output_name(txt_path: Path) -> str:
    # notebook 3 cell 8: stem = Path(file_to_process).stem.replace(" ", "_"); KOA_{stem}.pl
    return f"KOA_{Path(txt_path).stem.replace(' ', '_')}.pl"


def run_nb3_contract(client: LlmClient, txt_path: Path, bootstrap: str, example: str,
                     mods: PromptModifiers = PromptModifiers()) -> dict[str, Any]:
    ns = load_verbatim("_nb3_verbatim", client, sdk="legacy")
    Agent = ns["ModelGenerationAgent"]
    tbox = (drop_candidate_lists(bootstrap) if mods.candidate_list == "drop"
            else only_candidate_lists(bootstrap) if mods.candidate_list == "only" else bootstrap)
    ex = apply_example(example, mods.example)
    agent = Agent(file_path=str(txt_path), bootstrap=tbox, example=ex, max_parts=mods.max_parts)

    if mods.independent_items or mods.example == "drop" or mods.guide != "none":
        original = agent._build_initial_prompt

        def _patched() -> str:
            p = original()
            anchor = "- Ensure the output is syntactically valid Prolog."
            if mods.independent_items:
                p = p.replace(anchor, anchor + "\n        " + INDEPENDENT_NB3, 1)
            if mods.guide != "none":
                p = p.replace(anchor, anchor + "\n" + GUIDES[mods.guide].strip("\n"), 1)
            if mods.example == "drop":
                p = re.sub(r"Output Example:\n\s*---\n\s*\n\s*---\n\n\s*", "", p, count=1)
                p = p.replace(" using the output example", "", 1)
            return p

        agent._build_initial_prompt = _patched

    if mods.cont == "source":
        def _continuation(partial_prolog: str) -> str:
            return CONTINUATION_WITH_SOURCE.format(bootstrap=agent.bootstrap, content=agent.content,
                                                   partial=partial_prolog).strip()

        agent._build_continuation_prompt = _continuation

    if mods.chunk_chars:
        full = agent.content
        chunks = split_paragraph_chunks(full, mods.chunk_chars)
        outs = []
        for ch in chunks:
            agent.content = ch
            outs.append(agent.generate_prolog_model())
        text = agent._dedup_lines_keep_order("\n".join(outs).strip())
        n_chunks = len(chunks)
    else:
        text = agent.generate_prolog_model()
        n_chunks = 1
    return {"text": text, "chunks": n_chunks}


# ----------------------------------------------------------------------------------------
# Notebook 4 — Onboarding from UFO: SEM_UFO .pl + UFO base ontology → KOA_UFO_<id>.pl
# ----------------------------------------------------------------------------------------


def nb4_output_name(sem_pl_path: Path, ns: dict | None = None) -> str:
    # notebook 4 cell 23: out_file = persist_directory / f"KOA_UFO_{CONTRACT_ID}.pl"
    if ns is None:
        ns = load_verbatim("_nb4_verbatim", LlmClient(), sdk="legacy")
    return f"KOA_UFO_{ns['derive_contract_id_from_path'](Path(sem_pl_path))}.pl"


def _nb4_modified_enrichment(ns: dict, mods: PromptModifiers):
    """Replacement for run_clause_enrichment (nb4 cell 18) used ONLY when a modifier is active."""

    def run_clause_enrichment(prolog_text, contract_id, model, base_text="", max_clauses=25):
        clauses = ns["extract_contract_clauses"](prolog_text)[:max_clauses]
        _, md = ns["parse_contract_metadata_facts"](prolog_text)
        roles = ns["infer_partes_and_roles_pt"](prolog_text)
        idmap: dict[str, str] = {}
        if mods.short_ids:
            short = []
            for i, c in enumerate(clauses, 1):
                idmap[f"c{i}"] = c["id"]
                short.append(dict(c, id=f"c{i}"))
            clauses = short
        size = mods.clauses_per_call or len(clauses) or 1
        merged: dict[str, Any] = {"enrichment": []}
        for start in range(0, max(len(clauses), 1), size):
            group = clauses[start:start + size]
            prompt = ns["build_clause_enrichment_prompt"](contract_id=contract_id, clauses=group, metadata=md,
                                                          roles=roles, max_clauses=max_clauses)
            if mods.independent_items:
                anchor = "- Não invente fatos fora do texto; se houver dúvida, prefira notes e deixe relations vazio."
                prompt = prompt.replace(anchor, anchor + "\n" + INDEPENDENT_NB4, 1)
            if base_text:
                prompt += "\n\n# Ontologia base (excerto)\n" + base_text[:1800]
            res = ns["call_gemini_json"](model, prompt) or {}
            items = res.get("enrichment", []) if isinstance(res, dict) else []
            for it in items if isinstance(items, list) else []:
                if not isinstance(it, dict):
                    continue
                for key in ("clause_id", "clauseId", "clause"):
                    if key in it and str(it[key]) in idmap:
                        it[key] = idmap[str(it[key])]
                merged["enrichment"].append(it)
        return merged

    return run_clause_enrichment


def run_nb4_contract(client: LlmClient, sem_pl_path: Path, base_ontology_path: Path,
                     mods: PromptModifiers = PromptModifiers()) -> dict[str, Any]:
    ns = load_verbatim("_nb4_verbatim", client, sdk="legacy")
    # notebook 4 cell 3: gemini_model = genai.GenerativeModel('gemini-2.0-flash-lite')
    ns["gemini_model"] = ns["genai"].GenerativeModel("gemini-2.0-flash-lite")
    if mods.short_ids or mods.clauses_per_call or mods.independent_items:
        ns["run_clause_enrichment"] = _nb4_modified_enrichment(ns, mods)
    text = ns["build_ufo_model_for_contract"](
        contract_prolog_path=Path(sem_pl_path),
        base_ontology_path=Path(base_ontology_path),
        gemini_model=ns["gemini_model"],
    )
    return {"text": text, "output_name": nb4_output_name(sem_pl_path, ns)}


# ----------------------------------------------------------------------------------------
# Notebook 5 — Semantic Unpacking: user information needs (.txt) → canonical JSON/YAML/Prolog
# ----------------------------------------------------------------------------------------


def run_nb5(client: LlmClient, txt_file_path: Path, out_dir: Path,
            mods: PromptModifiers = PromptModifiers()) -> dict[str, Any]:
    ns = load_verbatim("_nb5_verbatim", client, sdk="new")
    out_dir.mkdir(parents=True, exist_ok=True)
    output_json_path = out_dir / "KOA_semantic_requirements_extracted.json"
    output_yaml_path = out_dir / "KOA_semantic_requirements_normalized.yml"
    output_prolog_path = out_dir / "KOA_semantic_requirements_normalized.pl"

    # cell 7
    raw_text = ns["read_txt_file"](str(txt_file_path))
    # cell 8
    chunks = ns["chunk_text"](raw_text) if not mods.chunk_chars else ns["chunk_text"](raw_text, max_chars=mods.chunk_chars)
    # cell 12
    canonical_all = ns["empty_canonical"](language="pt", source_id=os.path.basename(str(txt_file_path)))
    fix_calls = 0
    for i, ch in enumerate(chunks):
        prompt = ns["build_prompt"](ch, i)
        obj = ns["call_gemini_json"](prompt)
        errs = ns["validate_canonical"](obj)
        if errs:
            fix_calls += 1
            fix_prompt = (
                prompt
                + "\n\nVALIDATION_ERRORS:\n"
                + "\n".join(errs[:30])
                + "\n\nCorrija o JSON para validar no schema. Não invente novos itens; preserve evidências."
            )
            obj = ns["call_gemini_json"](fix_prompt)
            errs2 = ns["validate_canonical"](obj)
            if errs2:
                raise RuntimeError("JSON ainda inválido após correção. Erros (parcial):\n" + "\n".join(errs2[:30]))
        canonical_all = ns["merge_canonical"](canonical_all, obj)
    # cell 13
    normalize_items_by_label = ns["normalize_items_by_label"]
    canonical_norm = dict(canonical_all)
    canonical_norm["concepts"] = normalize_items_by_label(canonical_all["concepts"], "C_", "label")
    canonical_norm["entities"] = normalize_items_by_label(canonical_all["entities"], "E_", "label")
    canonical_norm["taxonomies"] = normalize_items_by_label(canonical_all["taxonomies"], "T_", "label")
    canonical_norm["question_frames"] = normalize_items_by_label(canonical_all["question_frames"], "QF_", "question")
    canonical_norm["relations"] = ns["normalize_predicates"](canonical_all["relations"])
    canonical_norm["relations"] = normalize_items_by_label(canonical_norm["relations"], "R_", "predicate")
    canonical_norm["constraints"] = normalize_items_by_label(canonical_all["constraints"], "K_", "kind")
    canonical_norm["decision_rules"] = normalize_items_by_label(canonical_all["decision_rules"], "D_", "label")
    norm_errors = ns["validate_canonical"](canonical_norm)
    # cell 14
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(canonical_norm, f, ensure_ascii=False, indent=2)
    # cell 15
    koa_yaml = ns["build_koa_yaml"](canonical_norm)
    with open(output_yaml_path, "w", encoding="utf-8") as f:
        ns["yaml"].safe_dump(koa_yaml, f, allow_unicode=True, sort_keys=False, width=120)
    # cell 16
    pl_text = ns["emit_prolog"](koa_yaml)
    with open(output_prolog_path, "w", encoding="utf-8") as f:
        f.write(pl_text)
    return {"chunks": len(chunks), "fix_calls": fix_calls, "normalized_validation_errors": len(norm_errors),
            "counts": {k: len(v) for k, v in canonical_norm.items() if isinstance(v, list)},
            "paths": [str(output_json_path), str(output_yaml_path), str(output_prolog_path)]}


# ----------------------------------------------------------------------------------------
# Notebook 6 — Semantic Ground Bootstrapping: requirements .pl → KOA_semantic_ground.pl
# ----------------------------------------------------------------------------------------


def run_nb6(client: LlmClient, requirements_pl: Path, out_dir: Path, contracts_dir_label: str = "contratos_COM_UFO",
            mods: PromptModifiers = PromptModifiers()) -> dict[str, Any]:
    ns = load_verbatim("_nb6_verbatim", client, sdk="new")
    out_dir.mkdir(parents=True, exist_ok=True)
    REQUIREMENTS_PROLOG_FILE = Path(requirements_pl)
    # cell 5
    req_text = REQUIREMENTS_PROLOG_FILE.read_text(encoding="utf-8", errors="ignore")
    call_gemini_text, clean_prolog_output = ns["call_gemini_text"], ns["clean_prolog_output"]
    DEFAULT_GEMINI_MODEL = ns["DEFAULT_GEMINI_MODEL"]
    # cell 9
    criteria_prompt = ns["CRITERIA_PROMPT"] + "\n\n" + req_text
    criteria_model_prolog = clean_prolog_output(call_gemini_text(model=DEFAULT_GEMINI_MODEL, prompt=criteria_prompt))
    (out_dir / "criteria_model.raw.pl").write_text(criteria_model_prolog, encoding="utf-8")
    # cell 10
    rules_prompt = (
        ns["SEMANTIC_RULES_PROMPT"]
        + "\n\n% --- CRITERIA MODEL ---\n"
        + criteria_model_prolog.strip()
        + "\n\n% --- SEMANTIC REQUIREMENTS ---\n"
        + req_text
    )
    semantic_rules_prolog = clean_prolog_output(call_gemini_text(model=DEFAULT_GEMINI_MODEL, prompt=rules_prompt))
    (out_dir / "semantic_rules.raw.pl").write_text(semantic_rules_prolog, encoding="utf-8")
    # cell 11
    checks = {
        "has_contrato_id": re.search(r"\bcontrato_\w+", semantic_rules_prolog) is not None,
        "has_clausula_id": re.search(r"\bclausula_\w+", semantic_rules_prolog) is not None,
        "has_supports_facts": re.search(r"\bsupports_\w+\(", semantic_rules_prolog) is not None,
        "has_requires_entity_type": re.search(r"requires_entity_type\(", semantic_rules_prolog) is not None,
    }
    if checks["has_contrato_id"] or checks["has_clausula_id"] or checks["has_supports_facts"] or checks["has_requires_entity_type"]:
        raise ValueError("Semantic rules contain forbidden contract-dependent content (contrato_*, clausula_*, supports_* or requires_entity_type).")
    # cell 12
    threshold = ns["extract_threshold"](criteria_model_prolog, default=0.70)
    ts = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None).isoformat() + "Z"
    header = (
        "% ===== KOA Semantic Ground (LLM-only, unified; contract-independent; no contract text) =====\n"
        f"% generated_at_utc: {ts}\n"
        f"% requirements_file: {REQUIREMENTS_PROLOG_FILE.name}\n"
        f"% contracts_dir: {contracts_dir_label}\n"
        f"% schema: satisfaction_threshold/1, criterion/1, req_criterion/2, criterion_target/2, question_operationalizes_criterion/2,\n"
        f"%         assessment_dimension/1, dimension_criterion/2, dimension_level/2, level_description/3,\n"
        f"%         level_rule/3, criterion_signature/2, sig_requires/2,\n"
        f"%         kb_*_alias/*, criterion_requires_*/*\n"
        f"% ===========================================================================\n\n"
    )
    criteria_clean = clean_prolog_output(criteria_model_prolog)
    rules_clean = clean_prolog_output(semantic_rules_prolog)
    out_text = header
    out_text += f"satisfaction_threshold({threshold:.2f}).\n\n"
    out_text += "% ---- CRITERIA MODEL (from requirements) ----\n"
    out_text += ns["remove_satisfaction_threshold_facts"](criteria_clean) + "\n\n"
    out_text += "% ---- SEMANTIC MATCHING RULES (contract-independent) ----\n"
    out_text += rules_clean + "\n"
    out_path = out_dir / "KOA_semantic_ground.pl"
    out_path.write_text(out_text, encoding="utf-8")
    return {"checks": checks, "chars": len(out_text), "paths": [str(out_path)]}
