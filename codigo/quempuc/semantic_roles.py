"""Semantic-role vocabulary for QuemPUC extraction — read FROM the ontologies.

The relation a production has with a concept is ``vivo:hasSubjectArea`` (the
generic «is about», KB name ``has_subject_area``) and the finer modes
``ontologies/quempuc_contribution.ttl`` declares as its ``rdfs:subPropertyOf``
(uses-as-method / proposes / applies-in-domain / …), each anchored to the CoReO
competence dimension it evidences. ``competence_grounding.contribution_roles()``
reads them, and ``competence_grounding.build_registry()`` projects them into the
KB as ``competence_relation/4`` (name, dimension, realization, meaning).

This module is only the extraction-side view of that vocabulary:

    load_roles()          — roles (name, description, dimension) from the ontology
    roles_prompt_block()  — the whitelist injected into the extraction prompt
    to_atom()             — normalise an LLM role string into a Prolog atom
                            (the whitelist of roles is the ontology's)

Nothing is discovered by LLM, nothing is cached, nothing is hardcoded: add or
change a role in the ``.ttl`` and every consumer follows.
"""
from __future__ import annotations

import logging
import re
import unicodedata

logger = logging.getLogger(__name__)

def to_atom(raw: str) -> str | None:
    """LLM role string → valid Prolog atom (snake_case, 2–30 chars) or None.

    Accents are transliterated first so "propõe" → "propoe", "método" → "metodo".
    """
    r = (raw or "").strip().lower()
    if not r:
        return None
    r = "".join(c for c in unicodedata.normalize("NFKD", r)
                if not unicodedata.combining(c))
    safe = re.sub(r"[^a-z0-9]+", "_", r).strip("_")
    return safe if 2 <= len(safe) <= 30 else None


def _key(s: str) -> str:
    """Case/punctuation-insensitive key: 'hasSubjectArea' == 'has_subject_area'."""
    return re.sub(r"[^a-z0-9]", "", (to_atom(s) or "").lower())


def canonical(raw: str, names: list[str] | set[str]) -> str | None:
    """The declared role name an LLM role string denotes, or None. Exact first;
    then the atom form; then ignoring case and underscores (the LLM may echo a
    reused term in its ontology spelling, hasSubjectArea for has_subject_area)."""
    raw = (raw or "").strip()
    if not raw:
        return None
    if raw in names:
        return raw
    a = to_atom(raw)
    if a in names:
        return a
    k = _key(raw)
    return next((n for n in names if _key(n) == k), None) if k else None


def load_roles() -> list[dict[str, str]]:
    """Roles declared in the ontology. Empty (and loud) if it cannot be read —
    the extraction must not run on an invented vocabulary."""
    try:
        from app.instances.competence_grounding import contribution_roles
        roles = contribution_roles()
    except Exception as exc:
        logger.error("semantic_roles: ontology unreadable — %s", exc)
        return []
    out: list[dict[str, str]] = []
    for r in roles:
        name = to_atom(r.get("role", ""))
        if not name:
            continue
        out.append({
            "name": name,
            "description": (r.get("meaning") or r.get("label") or "").strip(),
            "dimension": r.get("dimension", ""),
        })
    if not out:
        logger.error("semantic_roles: no contribution roles declared in the ontologies")
    return out


def role_names(roles: list[dict[str, str]] | None = None) -> list[str]:
    return [r["name"] for r in (roles if roles is not None else load_roles())]


def roles_prompt_block(roles: list[dict[str, str]] | None = None) -> str:
    """The vocabulary as a strict whitelist for the extraction prompt, with the
    CoReO dimension and the ontology's own meaning of each role."""
    roles = roles if roles is not None else load_roles()
    if not roles:
        return ""
    lines = []
    for r in roles:
        dim = f" [{r['dimension']}]" if r.get("dimension") else ""
        desc = f" — {r['description']}" if r.get("description") else ""
        lines.append(f"  {r['name']}{dim}{desc}")
    names = ", ".join(r["name"] for r in roles)
    return (
        f"USE SOMENTE estes papéis semânticos (não invente outros): {names}\n"
        "Papéis (nome [dimensão de competência CoReO] — significado):\n"
        + "\n".join(lines)
    )
