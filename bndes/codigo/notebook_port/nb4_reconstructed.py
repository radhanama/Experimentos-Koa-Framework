"""RECONSTRUCTED (not verbatim) version of the UFO projection that produced Antony's
``contratos_COM_UFO`` outputs (files dated 2026-02-17).

Why: the saved notebook 4 (last saved 2026-02-07) cannot have produced those files — its prompt
offers 7 non-UFO relation types and ≤3 relations per clause, its agents are always the generic
``contratante``/``contratado`` (bug in ``infer_partes_and_roles_pt``), it writes no trace JSON
and names files ``KOA_UFO_contract_ocs_NNN_YYYY.pl``. The reference files instead have
``KOA_UFO_<contract/1 id>.pl`` + ``_trace.json`` with ``role_grounding`` and per-clause
``raw.candidates`` / ``selected`` / ``validation_errors``, which matches thesis Appendix B.2.4
("parties interpreted according to permitted role classes, clauses analysed in terms of
permitted legal-moment classes").

What is reconstructed from the 64 reference traces (deterministic, high confidence):
  * contract id = argument of ``contract/1`` in the SEM_UFO file;
  * agents = ``contract_metadata`` contratante/contratado (+ cnpj_*), id = nb4 ``prolog_atom``;
    roles: contratante → service_customer_role, contratado → hired_service_provider_role;
  * one LLM call per ``contract_clause/4``; candidate fields exactly as in the traces;
  * ``bearer_hint`` ∈ {contracting_party, bndes, contracted_party, unknown} (or an agent id) →
    agent id; unknown hints / classes outside the 12 UFO-L classes → validation_errors, dropped;
  * selected = valid candidates sorted by confidence (desc, stable), at most 10 per clause;
  * .pl layout: UFO ontology, generated ABox (instance_of/plays_role/clause_of/
    legal_relation_instance), action catalog (action_type/action_label, sorted), original ABox.
What is NOT known: the prompt text. ``PROMPT`` below is written for this reconstruction.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from koa.notebook_port.compat import load_verbatim
from koa.notebook_port.llm import LlmClient
from koa.notebook_port.modifiers import PromptModifiers

UFO_LEGAL_MOMENTS = [  # = UFO_LEGAL_MOMENTS_ALLOWED in notebook 4 (cell 14)
    "right_to_action", "right_to_omission", "duty_to_act", "duty_to_omit",
    "permission_to_act", "permission_to_omit", "no_right_to_action", "no_right_to_omission",
    "power", "subjection", "disability", "immunity",
]
HINTS_CUSTOMER = {"contracting_party", "bndes"}
HINTS_PROVIDER = {"contracted_party"}
MAX_SELECTED = 10

PROMPT = """You are an expert in legal ontologies (UFO-L, the legal core of the Unified Foundational Ontology).
Interpret ONE contract clause in terms of UFO-L legal moments.

Contract: {contract_id}
Parties (role grounding):
{agents}

Permitted legal_moment_class values (use ONLY these):
{moments}

Permitted bearer_hint values: contracting_party (the contracting party / BNDES), bndes, contracted_party (the provider / CONTRATADO), unknown.

For the clause below, list every legal moment (rights, duties, permissions, powers, subjections, no-rights, disabilities, immunities) that the text explicitly establishes for a party.
For each candidate return:
- legal_moment_class: one permitted value
- bearer_hint: one permitted value (who bears the moment)
- action_id: short English snake_case action (e.g. pay_contracted_party, apply_penalties)
- action_label: short English label of the action
- evidence: literal excerpt of the clause supporting it
- confidence: number between 0 and 1
Correlative moments are welcome (e.g. a duty of one party and the corresponding right of the other).
Do not invent anything that is not in the clause text.{extra}

Return ONLY valid JSON, no markdown: {{"clause_id": "{clause_id}", "candidates": [ ... ]}}

Clause id: {clause_id}
Clause title: {title}
Clause text:
\"\"\"
{text}
\"\"\"
"""


def _ns(client: LlmClient) -> dict:
    return load_verbatim("_nb4_verbatim", client, sdk="legacy")


def role_grounding(prolog_text: str, ns: dict) -> dict[str, Any]:
    cid = None
    m = re.search(r"^contract\(\s*([^)]+?)\s*\)\.", prolog_text, re.M)
    if m:
        cid = m.group(1).strip().strip("'")
    meta: dict[str, str] = {}
    for mm in re.finditer(r"^contract_metadata\(\s*[^,]+,\s*([a-z_]+)\s*,\s*('(?:[^'\\]|\\.|'')*')\s*\)\.", prolog_text, re.M):
        meta.setdefault(mm.group(1), mm.group(2))
    agents, roles = [], []
    for key, cnpj_key, role in (("contratante", "cnpj_contratante", "service_customer_role"),
                                ("contratado", "cnpj_contratado", "hired_service_provider_role")):
        if key in meta:
            aid = ns["prolog_atom"](meta[key].strip("'"))
            agents.append({"agent_id": aid, "label": meta[key], "cnpj": meta.get(cnpj_key)})
            roles.append({"agent_id": aid, "role_class": role, "contract_id": cid})
    return {"contract_id": cid, "agents": agents, "roles": roles}


def _bearer(hint: str, grounding: dict) -> str | None:
    by_role = {r["role_class"]: r["agent_id"] for r in grounding["roles"]}
    ids = {a["agent_id"] for a in grounding["agents"]}
    h = (hint or "").strip()
    if h in HINTS_CUSTOMER:
        return by_role.get("service_customer_role", "unknown")
    if h in HINTS_PROVIDER:
        return by_role.get("hired_service_provider_role", "unknown")
    if h == "unknown":
        return "unknown"
    if h in ids:
        return h
    return None


def run_nb4r_contract(client: LlmClient, sem_pl_path: Path, base_ontology_path: Path,
                      mods: PromptModifiers = PromptModifiers()) -> dict[str, Any]:
    ns = _ns(client)
    model = ns["genai"].GenerativeModel("gemini-2.0-flash-lite")
    prolog_text = Path(sem_pl_path).read_text(encoding="utf-8")
    grounding = role_grounding(prolog_text, ns)
    contract_id = grounding["contract_id"] or ns["derive_contract_id_from_path"](Path(sem_pl_path))
    clauses = ns["extract_contract_clauses"](prolog_text)
    agents_txt = "\n".join(f"- {a['agent_id']} ({a['label']}) plays {r['role_class']}"
                           for a, r in zip(grounding["agents"], grounding["roles"])) or "- (none found)"
    extra = ""
    if mods.independent_items:
        extra = "\nThis clause is an independent item: use only its own text."
    trace_clauses: dict[str, Any] = {}
    selected_all: list[dict] = []
    for c in clauses:
        cid = c["id"]
        text = c["text"] if not mods.chunk_chars else c["text"][: mods.chunk_chars]
        prompt = PROMPT.format(contract_id=contract_id, agents=agents_txt, moments=", ".join(UFO_LEGAL_MOMENTS),
                               clause_id=cid, title=c["title"], text=text, extra=extra)
        try:
            raw = ns["call_gemini_json"](model, prompt)
        except Exception as exc:
            trace_clauses[cid] = {"raw": {}, "selected": [], "validation_errors": [f"llm: {exc}"[:200]]}
            continue
        cands = raw.get("candidates", []) if isinstance(raw, dict) else []
        errors, valid = [], []
        for i, cand in enumerate(cands if isinstance(cands, list) else []):
            if not isinstance(cand, dict):
                errors.append(f"cand[{i}]: not an object")
                continue
            lm = str(cand.get("legal_moment_class", "")).strip()
            if lm not in UFO_LEGAL_MOMENTS:
                errors.append(f"cand[{i}]: invalid legal_moment_class: {lm}")
                continue
            bearer = _bearer(str(cand.get("bearer_hint", "")), grounding)
            if bearer is None:
                errors.append(f"cand[{i}]: unexpected bearer_hint: {cand.get('bearer_hint')}")
                continue
            cand = dict(cand, bearer=bearer, action_id=ns["prolog_atom"](str(cand.get("action_id", "")), fallback="unspecified_action"))
            try:
                cand["confidence"] = float(cand.get("confidence") or 0)
            except (TypeError, ValueError):
                cand["confidence"] = 0.0
            valid.append(cand)
        sel = sorted(valid, key=lambda x: -x["confidence"])[:MAX_SELECTED]
        trace_clauses[cid] = {"raw": raw if isinstance(raw, dict) else {}, "selected": sel, "validation_errors": errors}
        selected_all += [dict(s, clause_id=cid) for s in sel]

    base_text = Path(base_ontology_path).read_text(encoding="utf-8").rstrip() + "\n"
    L = [f"% ===== KOA Combined Output | contract_id: {contract_id} =====", "", "% ===== 1) UFO Ontology =====",
         base_text, "% ===== 2) Generated UFO ABox =====",
         f"% UFO-only grounding generated from: {Path(sem_pl_path).name}", f"% contract_id: {contract_id}", "",
         f"instance_of({contract_id}, legal_service_agreement).", ""]
    L += [f"instance_of({a['agent_id']}, agent)." for a in grounding["agents"]] + [""]
    L += [f"plays_role({r['agent_id']}, {r['role_class']}, {contract_id})." for r in grounding["roles"]] + [""]
    L += [f"clause_of({c['id']}, {contract_id})." for c in clauses] + [""]
    L += [f"legal_relation_instance({s['clause_id']}, {s['legal_moment_class']}, {s['bearer']}, {s['action_id']})."
          for s in selected_all] + ["", "% --- Action catalog (local to this contract grounding) ---"]
    catalog: dict[str, str] = {}
    for s in selected_all:
        catalog.setdefault(s["action_id"], str(s.get("action_label") or s["action_id"]))
    for aid in sorted(catalog):
        L += [f"action_type({aid}).", f"action_label({aid}, {_q(catalog[aid])})."]
    L += ["", "% ===== 3) Original Contract ABox =====", prolog_text.rstrip(), "", "% ===== END ====="]
    trace = {"contract_id": contract_id, "source_file": Path(sem_pl_path).name, "role_grounding": grounding,
             "selected_moments": [{k: s.get(k) for k in ("clause_id", "legal_moment_class", "bearer", "action_id",
                                                          "evidence", "confidence")} for s in selected_all],
             "clauses": trace_clauses}
    return {"text": "\n".join(L) + "\n", "trace": trace, "output_name": f"KOA_UFO_{contract_id}.pl"}


def _q(s: str) -> str:
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
