"""Prompt modifiers for phase 2 (smaller models). All default to OFF = Antony's notebook exactly.

Each modifier says which step it applies to; a modifier that does not apply to a step is
ignored there (and the run records that it was inert). Model-side knobs (thinking level,
temperature, num_ctx) live on the LLM client, not here.

| modifier            | nb3 (text→ABox)                                   | nb4 (UFO enrichment)                        | nb5 (unpacking)        |
|---------------------|---------------------------------------------------|---------------------------------------------|------------------------|
| chunk_chars         | split contract text (paragraph boundaries) into   | —                                           | chunk_text(max_chars=) |
|                     | chunks ≤ N chars, one prompt per chunk, merged    |                                             |                        |
| clauses_per_call    | —                                                 | split the ≤25 clauses into calls of N       | —                      |
| short_ids           | —                                                 | clause ids → c1, c2… in prompt, mapped back | —                      |
| independent_items   | adds INDEPENDENT_NB3 sentence                     | adds INDEPENDENT_NB4 sentence               | —                      |
| candidate_list      | "drop": remove allowed_metadata_key/              | —                                           | —                      |
|                     | allowed_fact_type lists from the TBox             |                                             |                        |
| example             | "drop": no Output Example; "trim:N": first N chars| —                                           | —                      |
| max_parts           | nb3 continuation parts (notebook: 2)              | —                                           | —                      |
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

INDEPENDENT_NB3 = (
    "- Treat each clause of the contract as an independent item: extract the facts of a clause only from "
    "that clause's own text, and do not merge, skip or summarise clauses because of other clauses."
)
INDEPENDENT_NB4 = (
    "- Cada cláusula é um item independente: as notas e relações de uma cláusula devem vir apenas do "
    "texto dessa cláusula; produza uma entrada em enrichment para cada clause_id listado."
)


@dataclass(frozen=True)
class PromptModifiers:
    chunk_chars: int | None = None
    clauses_per_call: int | None = None
    short_ids: bool = False
    independent_items: bool = False
    candidate_list: str = "keep"      # keep | drop | only (only the allowed_* lists: exploratory)
    example: str = "keep"             # keep | drop | trim:N
    max_parts: int = 2                # nb3 ModelGenerationAgent default
    guide: str = "none"               # phase 3: extraction guidance version (prompt_guides.GUIDES)
    cont: str = "notebook"            # phase 3: notebook | source (continuation resends TBox + contract)

    @property
    def is_default(self) -> bool:
        return self == PromptModifiers()

    def as_dict(self) -> dict:
        return asdict(self)

    def label(self) -> str:
        if self.is_default:
            return "notebook"
        bits = []
        d = PromptModifiers()
        for k, v in asdict(self).items():
            if getattr(d, k) != v:
                bits.append(f"{k}={v}")
        return ",".join(bits)

    @classmethod
    def parse(cls, spec: str | None) -> "PromptModifiers":
        """Parse ``"chunk_chars=12000,short_ids,independent_items,candidate_list=drop"``."""
        if not spec or spec in ("notebook", "none"):
            return cls()
        kw: dict = {}
        for item in spec.split(","):
            item = item.strip()
            if not item:
                continue
            k, _, v = item.partition("=")
            k = k.strip()
            if k not in cls.__dataclass_fields__:
                raise ValueError(f"unknown modifier {k!r}")
            typ = cls.__dataclass_fields__[k].type
            if not v:
                kw[k] = True
            elif "int" in str(typ):
                kw[k] = int(v)
            elif "bool" in str(typ):
                kw[k] = v.lower() in ("1", "true", "yes", "on")
            else:
                kw[k] = v
        return cls(**kw)


def only_candidate_lists(tbox: str) -> str:
    """Keep only the frozen vocabulary (allowed_metadata_key/1, allowed_fact_type/1) + the fallback comment lines."""
    keep = [ln for ln in tbox.splitlines() if re.match(r"\s*allowed_(metadata_key|fact_type)\(", ln)
            or "Fallback" in ln or "_raw(" in ln]
    return "\n".join(keep) + "\n"


def compact_example(sem_text: str, max_chars: int = 7000, clause_chars: int = 90, value_chars: int = 110) -> str:
    # NB: the ids alone (contract id + long clause ids in 73 lines) take ~8k chars, so the result is ~10k, not 7k.
    """Exploratory (post-hoc, 28/10): a short example that still shows the whole schema — contract/1, all metadata,
    EVERY contract_clause/4 (text shortened) and ONE contract_clause_fact/5 per fact type, preferring facts whose
    value is a ';'-list (lists shortened to 3 items). Built from the stand-in example (SEM_UFO 048)."""
    from koa.notebook_port.prolog_facts import read_statements

    def q(x: str) -> str:
        return "'" + str(x).replace("\\", "\\\\").replace("'", "\\'") + "'"

    def val(x, n: int) -> str:
        """Prolog rendering of a fact value: lists stay lists (first 3 items, each shortened)."""
        if isinstance(x, list):
            items = [q(cut(i, max(20, n // 3))) for i in x[:3]]
            return "[" + ", ".join(items) + (", '...'" if len(x) > 3 else "") + "]"
        return q(cut(x, n))

    def is_list(x) -> bool:
        return isinstance(x, list) or ";" in str(x)

    def cut(x: str, n: int) -> str:
        x = str(x)
        if " ; " in x or "; " in x:
            parts = re.split(r"\s;\s|;\s", x)
            x = " ; ".join(parts[:3]) + (" ; ..." if len(parts) > 3 else "")
        return x if len(x) <= n else x[: n].rstrip() + "..."

    pf = read_statements(sem_text)
    lines: list[str] = []
    for st in pf.facts("contract", 1):
        lines.append(st.text + ".")
    lines.append("")
    for st in pf.facts("contract_metadata", 3) + pf.facts("contract_metadata_raw"):
        lines.append(st.text + ".")
    lines.append("")
    by_type: dict = {}
    for st in pf.facts("contract_clause_fact", 5):
        t = str(st.args[2])
        if t not in by_type or (is_list(st.args[3]) and not is_list(by_type[t].args[3])):
            by_type[t] = st
    facts_by_clause: dict = {}
    for st in by_type.values():
        facts_by_clause.setdefault(str(st.args[1]), []).append(st)
    for st in pf.facts("contract_clause", 4):
        cid = str(st.args[1])
        title = str(st.args[2])
        if st.recovered or len(title) > 160:   # 048 has one unterminated clause that swallows later text
            title = title[:80].rstrip()
        lines.append(f"contract_clause({st.args[0]}, {cid}, {q(title)}, {q(cut(st.args[3], clause_chars))}).")
        for f in facts_by_clause.get(cid, []):
            lines.append(f"contract_clause_fact({f.args[0]}, {cid}, {f.args[2]}, {val(f.args[3], value_chars)}, "
                         f"{val(f.args[4], 20)}).")
    text = "\n".join(lines) + "\n"
    if len(text) > max_chars and value_chars > 30:
        return compact_example(sem_text, max_chars, max(30, clause_chars - 20), max(30, value_chars - 20))
    return text


def drop_candidate_lists(tbox: str) -> str:
    """Remove the frozen vocabulary lists (allowed_metadata_key/1, allowed_fact_type/1) from the TBox."""
    out = [ln for ln in tbox.splitlines() if not re.match(r"\s*allowed_(metadata_key|fact_type)\(", ln)]
    return "\n".join(out) + ("\n" if tbox.endswith("\n") else "")


def apply_example(example: str, mode: str) -> str:
    if mode == "keep":
        return example
    if mode == "drop":
        return ""
    if mode == "compact":
        return compact_example(example)
    if mode.startswith("trim:"):
        n = int(mode.split(":", 1)[1])
        cut = example[:n]
        # end on a complete fact
        last = cut.rfind(".\n")
        return cut[: last + 1] + "\n" if last > 0 else cut
    raise ValueError(f"bad example mode {mode!r}")


def split_paragraph_chunks(text: str, max_chars: int) -> list[str]:
    """Greedy paragraph packing into chunks ≤ max_chars (hard split for giant paragraphs)."""
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    buf = ""
    for p in paras:
        if len(buf) + len(p) + 2 <= max_chars:
            buf = f"{buf}\n\n{p}" if buf else p
            continue
        if buf:
            chunks.append(buf)
        if len(p) > max_chars:
            for i in range(0, len(p), max_chars):
                chunks.append(p[i:i + max_chars])
            buf = ""
        else:
            buf = p
    if buf:
        chunks.append(buf)
    return chunks
