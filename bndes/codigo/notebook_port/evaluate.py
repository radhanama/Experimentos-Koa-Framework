"""Deterministic evaluation (no LLM judge) of a run against Antony's reference outputs or another run.

Every metric is a count or a precision/recall over normalised keys (case, accents and separators
removed — see ``prolog_facts.norm``). Clauses are matched by their ordinal ("CLÁUSULA DÉCIMA
SEGUNDA" → 12) so differently-worded clause ids still align.

* nb3 (text → ABox, SEM_UFO): metadata pairs, clauses, typed clause facts, value-level facts,
  TBox conformance, parse validity.
* nb4 (UFO projection, COM_UFO): agents, roles, clauses, legal relations by (clause, moment,
  role) and by moment family, action similarity, parse validity of the generated section.
* nb5 (unpacking): concepts, taxonomies, question frames, rules; evidence grounding in the input.
* nb6 (semantic ground): predicate inventory, criteria, integrity rules from the prompt, tag and
  alias overlap.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from koa.notebook_port.prolog_facts import (
    Compound,
    ParsedFile,
    clause_ordinal,
    jaccard,
    norm,
    read_statements,
)

# ------------------------------------------------------------------------------- basics


def prf(hyp: Iterable, ref: Iterable) -> dict[str, Any]:
    """Multiset precision/recall/F1."""
    H, R = Counter(hyp), Counter(ref)
    tp = sum((H & R).values())
    nh, nr = sum(H.values()), sum(R.values())
    p = tp / nh if nh else (1.0 if not nr else 0.0)
    r = tp / nr if nr else (1.0 if not nh else 0.0)
    f = 2 * p * r / (p + r) if (p + r) else 0.0
    return {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "tp": tp, "n_hyp": nh, "n_ref": nr}


def soft_prf(hyp_groups: dict, ref_groups: dict, threshold: float) -> dict[str, Any]:
    """Greedy one-to-one matching of texts inside the same group key by token Jaccard ≥ threshold."""
    tp = nh = nr = 0
    for key in set(hyp_groups) | set(ref_groups):
        hs, rs = list(hyp_groups.get(key, [])), list(ref_groups.get(key, []))
        nh += len(hs)
        nr += len(rs)
        pairs = sorted(((jaccard(h, r), i, j) for i, h in enumerate(hs) for j, r in enumerate(rs)), reverse=True)
        used_h, used_r = set(), set()
        for s, i, j in pairs:
            if s < threshold:
                break
            if i in used_h or j in used_r:
                continue
            used_h.add(i)
            used_r.add(j)
            tp += 1
    p = tp / nh if nh else (1.0 if not nr else 0.0)
    r = tp / nr if nr else (1.0 if not nh else 0.0)
    f = 2 * p * r / (p + r) if (p + r) else 0.0
    return {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "tp": tp, "n_hyp": nh, "n_ref": nr,
            "threshold": threshold}


def parse_stats(pf: ParsedFile) -> dict[str, Any]:
    kinds = Counter(s.kind for s in pf.statements)
    facts = kinds.get("fact", 0)
    errs = kinds.get("error", 0)
    return {"statements": len(pf.statements), "facts": facts, "rules": kinds.get("rule", 0),
            "errors": errs, "recovered": sum(1 for s in pf.statements if s.recovered),
            "repaired_semicolon": pf.repaired,
            "unterminated_tail": bool(pf.trailing),
            "valid_ratio": round(facts / (facts + errs), 4) if (facts + errs) else 0.0}


def _s(x) -> str:
    """Atom/string argument as plain text (lists joined)."""
    if isinstance(x, list):
        return " ; ".join(_s(i) for i in x)
    if isinstance(x, Compound):
        return f"{x.name}({', '.join(_s(a) for a in x.args)})"
    return str(x)


def clause_key(*texts) -> str:
    o = clause_ordinal(*texts)
    if o is not None:
        return f"c{o:02d}"
    for t in texts:
        if t:
            return "id:" + norm(t).replace(" ", "_")
    return "?"


# ------------------------------------------------------------------------------- nb3 (SEM_UFO)


def _abox_view(pf: ParsedFile) -> dict[str, Any]:
    clauses = {}
    for s in pf.facts("contract_clause", 4):
        cid, title, text = _s(s.args[1]), _s(s.args[2]), _s(s.args[3])
        clauses[cid] = {"key": clause_key(title, cid), "title": title, "text": text}
    id2key = {cid: c["key"] for cid, c in clauses.items()}

    def ck(cid: str) -> str:
        return id2key.get(cid) or clause_key(cid)

    meta = []
    for s in pf.facts("contract_metadata", 3):
        key = norm(_s(s.args[1])).replace(" ", "_")
        vals = s.args[2] if isinstance(s.args[2], list) else [s.args[2]]
        meta += [(key, norm(_s(v))) for v in vals]
    facts = []
    for s in pf.facts("contract_clause_fact", 5) + pf.facts("contract_clause_fact", 4):
        facts.append((ck(_s(s.args[1])), norm(_s(s.args[2])).replace(" ", "_"), _s(s.args[3])))
    return {
        "clauses": clauses, "meta": meta, "facts": facts,
        "raw_meta": len(pf.facts("contract_metadata_raw")),
        "raw_facts": len(pf.facts("contract_clause_fact_raw")),
        "contract_ids": [_s(s.args[0]) for s in pf.facts("contract", 1)],
        "predicates": dict(Counter(f"{s.name}/{len(s.args)}" for s in pf.statements if s.kind == "fact")),
    }


def _tbox_vocab(tbox_text: str) -> tuple[set[str], set[str]]:
    keys = set(re.findall(r"allowed_metadata_key\(([a-z0-9_]+)\)", tbox_text or ""))
    types = set(re.findall(r"allowed_fact_type\(([a-z0-9_]+)\)", tbox_text or ""))
    return keys, types


def value_key(v) -> frozenset:
    return frozenset(norm(_s(v)).split())


def boilerplate_values(ref_texts: Iterable[str], min_contracts: int = 3) -> set[frozenset]:
    """Normalised fact/metadata values that occur in >= ``min_contracts`` different reference files."""
    seen: Counter = Counter()
    for t in ref_texts:
        v = _abox_view(read_statements(t))
        keys = {value_key(x) for _k, _t, x in v["facts"]} | {frozenset(val.split()) for _k, val in v["meta"]}
        seen.update(k for k in keys if k)
    return {k for k, n in seen.items() if n >= min_contracts}


def eval_abox(hyp_text: str, ref_text: str, tbox_text: str = "", boilerplate: set | None = None) -> dict[str, Any]:
    H, R = read_statements(hyp_text), read_statements(ref_text)
    h, r = _abox_view(H), _abox_view(R)
    hk = {c["key"] for c in h["clauses"].values()}
    rk = {c["key"] for c in r["clauses"].values()}
    by_key_h = {c["key"]: c for c in h["clauses"].values()}
    by_key_r = {c["key"]: c for c in r["clauses"].values()}
    common = sorted(hk & rk)
    text_j = [jaccard(by_key_h[k]["text"], by_key_r[k]["text"]) for k in common]
    keys_allowed, types_allowed = _tbox_vocab(tbox_text)

    def conf(items, allowed):
        items = list(items)
        return round(sum(1 for i in items if i in allowed) / len(items), 4) if (items and allowed) else None

    gh, gr = defaultdict(list), defaultdict(list)
    for k, _t, v in h["facts"]:
        gh[k].append(v)
    for k, _t, v in r["facts"]:
        gr[k].append(v)
    specific = {}
    if boilerplate is not None:
        sh, sr = defaultdict(list), defaultdict(list)
        for k, _t, v in h["facts"]:
            if value_key(v) not in boilerplate:
                sh[k].append(v)
        for k, _t, v in r["facts"]:
            if value_key(v) not in boilerplate:
                sr[k].append(v)
        specific = {
            "clause_facts_value_specific": soft_prf(sh, sr, threshold=0.5),
            "metadata_pairs_specific": prf([m for m in h["meta"] if frozenset(m[1].split()) not in boilerplate],
                                           [m for m in r["meta"] if frozenset(m[1].split()) not in boilerplate]),
        }
    return {
        **specific,
        "parse": parse_stats(H),
        "parse_ref": parse_stats(R),
        "metadata_pairs": prf(h["meta"], r["meta"]),
        "metadata_keys": prf(set(k for k, _ in h["meta"]), set(k for k, _ in r["meta"])),
        "clauses": prf(hk, rk),
        "clause_text_jaccard": round(sum(text_j) / len(text_j), 4) if text_j else 0.0,
        "clause_facts_typed": prf([(k, t) for k, t, _ in h["facts"]], [(k, t) for k, t, _ in r["facts"]]),
        "clause_facts_value": soft_prf(gh, gr, threshold=0.5),
        "counts": {"clauses": [len(hk), len(rk)], "clause_facts": [len(h["facts"]), len(r["facts"])],
                   "metadata": [len(h["meta"]), len(r["meta"])],
                   "raw_fallback_meta": [h["raw_meta"], r["raw_meta"]],
                   "raw_fallback_facts": [h["raw_facts"], r["raw_facts"]]},
        "tbox_conformance": {
            "metadata_keys_in_tbox": [conf((k for k, _ in h["meta"]), keys_allowed), conf((k for k, _ in r["meta"]), keys_allowed)],
            "fact_types_in_tbox": [conf((t for _, t, _ in h["facts"]), types_allowed), conf((t for _, t, _ in r["facts"]), types_allowed)],
        },
        "tbox_predicates_share": [_tbox_share(h["predicates"]), _tbox_share(r["predicates"])],
        "contract_ids": [h["contract_ids"], r["contract_ids"]],
        "predicates": [h["predicates"], r["predicates"]],
    }


# predicates declared by the frozen TBox (KOA_ontology_bootstrap.pl) + its two documented fallbacks
TBOX_PREDICATES = {"contract/1", "contract_clause/4", "contract_clause_fact/5", "contract_metadata/3",
                   "contract_metadata_raw/4", "contract_clause_fact_raw/5"}


def _tbox_share(preds: dict[str, int]) -> float:
    tot = sum(preds.values())
    return round(sum(v for k, v in preds.items() if k in TBOX_PREDICATES) / tot, 4) if tot else 0.0


# ------------------------------------------------------------------------------- nb4 (COM_UFO)

# nb4 (saved notebook) vocabulary → UFO-L legal moment classes used by the reference outputs.
MOMENT_MAP = {
    "duty_to_pay": "duty_to_act", "duty_to_refrain": "duty_to_omit", "right_to_claim": "right_to_action",
    "right_to_deduct": "right_to_action",
}
FAMILY = [("no_right", "no_right"), ("duty", "duty"), ("right", "right"), ("permission", "permission"),
          ("power", "power"), ("subjection", "subjection"), ("disability", "disability"), ("immunity", "immunity")]


def moment_family(m: str) -> str:
    for pre, fam in FAMILY:
        if m.startswith(pre):
            return fam
    return "other"


def generated_section(text: str) -> str:
    """Only the part of a UFO file produced by the projection step (no copied base ontology/trace)."""
    for start, end in (("% ===== 2) Generated UFO ABox =====", "% ===== 3) Original Contract ABox ====="),
                       ("% --- UFO-only ABox (determinístico) ---", "% --- Rastreio: fatos originais")):
        i = text.find(start)
        if i >= 0:
            j = text.find(end, i)
            return text[i:j if j > 0 else len(text)]
    return text


def _ufo_view(pf: ParsedFile) -> dict[str, Any]:
    roles_of = {}
    plays = []
    for s in pf.facts("plays_role", 3):
        a, role = _s(s.args[0]), _s(s.args[1])
        roles_of[a] = role
        plays.append((norm(a), role))
    agents = [norm(_s(s.args[0])) for s in pf.facts("instance_of", 2) if _s(s.args[1]) == "agent"]
    clause_of = [clause_key(_s(s.args[0])) for s in pf.facts("clause_of", 2)]
    rels = []
    seen = set()
    for s in pf.facts("legal_relation_instance", 4):
        if not s.is_ground:
            continue
        key = tuple(_s(a) for a in s.args)
        if key in seen:      # the correlations block repeats the overlay facts
            continue
        seen.add(key)
        c, m, b, a = key
        role = b if b.endswith("_role") else roles_of.get(b, "agent:" + norm(b))
        mm = MOMENT_MAP.get(m, m)
        rels.append({"clause": clause_key(c), "moment_raw": m, "moment": mm, "family": moment_family(mm),
                     "role": role, "action": a.replace("_", " ")})
    return {"agents": agents, "plays": plays, "clauses": clause_of, "rels": rels,
            "notes": len(pf.facts("notes", 2)), "actions_catalog": len(pf.facts("action_type", 1))}


def eval_ufo(hyp_text: str, ref_text: str) -> dict[str, Any]:
    Hs, Rs = generated_section(hyp_text), generated_section(ref_text)
    H, R = read_statements(Hs), read_statements(Rs)
    h, r = _ufo_view(H), _ufo_view(R)
    fam = {}
    for f in sorted({x["family"] for x in h["rels"]} | {x["family"] for x in r["rels"]}):
        fam[f] = prf([(x["clause"], x["role"]) for x in h["rels"] if x["family"] == f],
                     [(x["clause"], x["role"]) for x in r["rels"] if x["family"] == f])
    gh, gr = defaultdict(list), defaultdict(list)
    for x in h["rels"]:
        gh[(x["clause"], x["role"])].append(x["action"])
    for x in r["rels"]:
        gr[(x["clause"], x["role"])].append(x["action"])
    return {
        "parse": parse_stats(H),
        "parse_ref": parse_stats(R),
        "agents": prf(set(h["agents"]), set(r["agents"])),
        "roles": prf({p[1] for p in h["plays"]}, {p[1] for p in r["plays"]}),
        "clauses": prf(set(h["clauses"]), set(r["clauses"])),
        "relations_clause_moment_role": prf([(x["clause"], x["moment"], x["role"]) for x in h["rels"]],
                                            [(x["clause"], x["moment"], x["role"]) for x in r["rels"]]),
        "relations_clause_role": prf([(x["clause"], x["role"]) for x in h["rels"]],
                                     [(x["clause"], x["role"]) for x in r["rels"]]),
        "relations_moment_role": prf([(x["moment"], x["role"]) for x in h["rels"]],
                                     [(x["moment"], x["role"]) for x in r["rels"]]),
        "clauses_with_relations": prf({x["clause"] for x in h["rels"]}, {x["clause"] for x in r["rels"]}),
        "by_family_clause_role": fam,
        "actions_soft": soft_prf(gh, gr, threshold=0.34),
        "counts": {"relations": [len(h["rels"]), len(r["rels"])], "notes": [h["notes"], r["notes"]],
                   "agents": [len(h["agents"]), len(r["agents"])],
                   "action_catalog": [h["actions_catalog"], r["actions_catalog"]],
                   "moments": [dict(Counter(x["moment_raw"] for x in h["rels"])),
                               dict(Counter(x["moment_raw"] for x in r["rels"]))],
                   "roles": [dict(Counter(x["role"] for x in h["rels"])), dict(Counter(x["role"] for x in r["rels"]))]},
        "llm_overlay_empty": "(Nenhum enrichment materializado.)" in Hs,
    }


# ------------------------------------------------------------------------------- nb5 (unpacking)


def eval_unpacking(hyp: dict, ref: dict, source_text: str = "") -> dict[str, Any]:
    src = norm(source_text)

    def grounded(d: dict) -> float | None:
        quotes = [ev.get("quote", "") for k in ("concepts", "entities", "relations", "constraints", "taxonomies",
                                                "decision_rules", "question_frames")
                  for it in d.get(k, []) for ev in (it.get("evidence") or []) if isinstance(ev, dict)]
        if not quotes or not src:
            return None
        return round(sum(1 for q in quotes if norm(q) and norm(q) in src) / len(quotes), 4)

    def labels(d, k, f):
        return [it.get(f) or "" for it in d.get(k, [])]

    return {
        "concepts_exact": prf({norm(x) for x in labels(hyp, "concepts", "label")},
                              {norm(x) for x in labels(ref, "concepts", "label")}),
        "concepts_soft": soft_prf({"": labels(hyp, "concepts", "label")}, {"": labels(ref, "concepts", "label")}, 0.5),
        "taxonomies_soft": soft_prf({"": labels(hyp, "taxonomies", "label")}, {"": labels(ref, "taxonomies", "label")}, 0.5),
        "taxonomy_levels_soft": soft_prf({"": [lv.get("label", "") for t in hyp.get("taxonomies", []) for lv in t.get("levels", [])]},
                                         {"": [lv.get("label", "") for t in ref.get("taxonomies", []) for lv in t.get("levels", [])]}, 0.5),
        "question_frames_soft": soft_prf({"": labels(hyp, "question_frames", "question")},
                                         {"": labels(ref, "question_frames", "question")}, 0.6),
        "counts": {k: [len(hyp.get(k, [])), len(ref.get(k, []))]
                   for k in ("concepts", "entities", "relations", "constraints", "taxonomies", "decision_rules", "question_frames")},
        "evidence_grounded_in_input": [grounded(hyp), grounded(ref)],
    }


# ------------------------------------------------------------------------------- nb6 (semantic ground)


def _ground_view(pf: ParsedFile) -> dict[str, Any]:
    preds = Counter(f"{s.name}/{len(s.args)}" for s in pf.statements if s.kind in ("fact", "rule"))
    qfs = {_s(s.args[0]) for s in pf.facts("question_frame", 1)}
    reqc = Counter(_s(s.args[0]) for s in pf.facts("req_criterion", 2))
    sigs = defaultdict(set)
    tags = []
    for s in pf.facts("sig_requires", 2):
        sig, req = _s(s.args[0]), s.args[1]
        if isinstance(req, Compound):
            sigs[sig].add(req.name)
            tags.append((req.name, norm(_s(req.args[-1])) if req.args else ""))
    crit_sig = {_s(s.args[0]) for s in pf.facts("criterion_signature", 2)}
    anchored = [sig for sig, reqs in sigs.items()
                if reqs & {"requires_normative_kind", "requires_action", "requires_relation"}]
    aliases = []
    for s in pf.statements:
        if s.kind == "fact" and s.name.startswith("kb_") and s.name.endswith("_alias") and s.args:
            alts = s.args[-1]
            for a in alts if isinstance(alts, list) else [alts]:
                aliases.append(norm(_s(a)))
    return {"preds": preds, "qfs": qfs, "reqc": reqc, "tags": tags, "aliases": aliases,
            "criteria": {_s(s.args[0]) for s in pf.facts("criterion", 1)},
            "crit_with_sig": crit_sig, "signatures": len(sigs), "anchored": len(anchored),
            "levels": len(pf.facts("dimension_level", 2)), "level_rules": len(pf.facts("level_rule", 3))}


def eval_ground(hyp_text: str, ref_text: str) -> dict[str, Any]:
    H, R = read_statements(hyp_text), read_statements(ref_text)
    h, r = _ground_view(H), _ground_view(R)

    def integrity(v):
        q = v["qfs"]
        return {"question_frames": len(q),
                "qf_with_exactly_one_criterion": round(sum(1 for x in q if v["reqc"].get(x) == 1) / len(q), 4) if q else None,
                "criteria": len(v["criteria"]),
                "criteria_with_signature": round(len(v["criteria"] & v["crit_with_sig"]) / len(v["criteria"]), 4) if v["criteria"] else None,
                "signatures": v["signatures"],
                "signatures_anchored": round(v["anchored"] / v["signatures"], 4) if v["signatures"] else None,
                "dimension_levels": v["levels"], "level_rules": v["level_rules"]}

    return {
        "parse": parse_stats(H), "parse_ref": parse_stats(R),
        "integrity": [integrity(h), integrity(r)],
        "question_frames_copied": prf(h["qfs"], r["qfs"]),
        "requirement_tags": prf(set(h["tags"]), set(r["tags"])),
        "alias_strings": prf(set(h["aliases"]), set(r["aliases"])),
        "predicates": [dict(h["preds"]), dict(r["preds"])],
    }


# ------------------------------------------------------------------------------- aggregation


def flatten(d: Any, prefix: str = "") -> dict[str, float]:
    out: dict[str, float] = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(d, list) and len(d) == 2 and not any(isinstance(x, (list, str)) for x in d):
        # [hyp, ref] pairs (counts, conformance, integrity dicts)
        for name, v in zip(("hyp", "ref"), d):
            if v is not None:
                out.update(flatten(v, f"{prefix}.{name}"))
    elif isinstance(d, bool):
        out[prefix] = float(d)
    elif isinstance(d, (int, float)):
        out[prefix] = float(d)
    return out


def macro_mean(results: list[dict]) -> dict[str, float]:
    flat = [flatten(r) for r in results]
    keys = sorted(set().union(*flat)) if flat else []
    return {k: round(sum(f[k] for f in flat if k in f) / sum(1 for f in flat if k in f), 4) for k in keys}


def load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------- strong-model core (nb3)


def specific_facts(text: str, boilerplate: set) -> dict[str, list[str]]:
    """clause_key -> [values] of contract-specific (non-boilerplate) clause facts of an ABox."""
    out: dict[str, list[str]] = defaultdict(list)
    for k, _t, v in _abox_view(read_statements(text))["facts"]:
        if value_key(v) not in boilerplate:
            out[k].append(v)
    return out


def strong_core(texts: list[str], boilerplate: set, min_support: int = 2, threshold: float = 0.5) -> dict[str, list[str]]:
    """Facts present (soft match: same clause, token Jaccard >= threshold) in >= min_support of the runs."""
    runs = [specific_facts(t, boilerplate) for t in texts]
    core: dict[str, list[str]] = defaultdict(list)
    for i, run in enumerate(runs):
        for ck, vals in run.items():
            for v in vals:
                support = 1 + sum(1 for j, other in enumerate(runs) if j != i
                                  and any(jaccard(v, w) >= threshold for w in other.get(ck, [])))
                if support >= min_support and not any(jaccard(v, c) >= threshold for c in core[ck]):
                    core[ck].append(v)
    return dict(core)


def eval_vs_core(hyp_text: str, core: dict[str, list[str]], boilerplate: set) -> dict[str, Any]:
    return {"core_facts_specific": soft_prf(specific_facts(hyp_text, boilerplate), core, threshold=0.5),
            "core_size": sum(len(v) for v in core.values())}


# ------------------------------------------------------------------------------- nb3 primary v2 (post-hoc, 28/10)
# v1 (clause_facts_value_specific) matches whole facts by token Jaccard >= 0.5 and so penalises granularity: the
# reference often packs a list into one fact ("a ; b ; c"), a model that writes one fact per item matches nothing.
# v2 explodes ';'-lists into items on both sides, filters boilerplate at item level, and matches items within the
# same clause key by Jaccard >= 0.5 OR containment >= 0.8 (both items with >= 2 tokens), one-to-one, greedy.

_ITEM_SPLIT = re.compile(r"\s;\s|;\s")


def _items_of(value) -> list[frozenset]:
    return [t for t in (frozenset(norm(p).split()) for p in _ITEM_SPLIT.split(_s(value))) if t]


def item_boilerplate(ref_texts: Iterable[str], min_contracts: int = 3) -> set[frozenset]:
    seen: Counter = Counter()
    for t in ref_texts:
        keys = set()
        for _k, _t, v in _abox_view(read_statements(t))["facts"]:
            keys.update(_items_of(v))
        seen.update(keys)
    return {k for k, n in seen.items() if n >= min_contracts}


def clause_items(text: str, boiler: set) -> dict[str, set]:
    out: dict[str, set] = defaultdict(set)
    for k, _t, v in _abox_view(read_statements(text))["facts"]:
        for it in _items_of(v):
            if it not in boiler:
                out[k].add(it)
    return out


def _item_sim(a: frozenset, b: frozenset) -> float:
    inter = len(a & b)
    j = inter / len(a | b)
    m = min(len(a), len(b))
    c = inter / m if m else 0.0
    return max(j, c if (m >= 2 and c >= 0.8) else 0.0)


def items_prf(hg: dict, rg: dict, threshold: float = 0.5) -> dict[str, Any]:
    tp = nh = nr = 0
    for k in set(hg) | set(rg):
        hs, rs = list(hg.get(k, ())), list(rg.get(k, ()))
        nh += len(hs)
        nr += len(rs)
        pairs = sorted(((_item_sim(h, r), i, j) for i, h in enumerate(hs) for j, r in enumerate(rs)), reverse=True)
        uh, ur = set(), set()
        for s, i, j in pairs:
            if s < threshold:
                break
            if i in uh or j in ur:
                continue
            uh.add(i)
            ur.add(j)
            tp += 1
    p = tp / nh if nh else (1.0 if not nr else 0.0)
    r = tp / nr if nr else (1.0 if not nh else 0.0)
    f = 2 * p * r / (p + r) if (p + r) else 0.0
    return {"p": round(p, 4), "r": round(r, 4), "f1": round(f, 4), "tp": tp, "n_hyp": nh, "n_ref": nr}


def grounding(hyp_text: str, contract_text: str, example_text: str, boiler: set) -> dict[str, Any]:
    """Share of specific items (>= 3 tokens) whose tokens are >= 80% in the contract text (anchored), and share
    that are >= 80% in the example contract (048) instead (copied from the example)."""
    ct = set(norm(contract_text).split())
    ex = set(norm(example_text).split())
    n = g = c = 0
    for its in clause_items(hyp_text, boiler).values():
        for t in its:
            if len(t) < 3:
                continue
            n += 1
            if len(t & ct) / len(t) >= 0.8:
                g += 1
            elif len(t & ex) / len(t) >= 0.8:
                c += 1
    return {"items": n, "anchored": round(g / n, 4) if n else None, "copied_from_example": round(c / n, 4) if n else None}


def eval_abox_v2(hyp_text: str, ref_text: str, boiler: set, contract_text: str = "", example_text: str = "") -> dict:
    out = {"clause_items_v2": items_prf(clause_items(hyp_text, boiler), clause_items(ref_text, boiler))}
    if contract_text:
        out["grounding"] = grounding(hyp_text, contract_text, example_text, boiler)
    return out
