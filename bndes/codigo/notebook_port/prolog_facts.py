"""Small, tolerant Prolog reader for evaluation (no SWI-Prolog needed).

``read_statements(text)`` splits a file into clauses ending in ``.`` (respecting quotes, comments,
brackets) and parses each into a term tree. A statement that cannot be parsed is counted as a
parse error. Terms: ``str`` for atoms/strings/numbers, ``list`` for lists, ``Compound(name, args)``.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Compound:
    name: str
    args: tuple


@dataclass
class Statement:
    text: str
    kind: str                 # fact | rule | directive | error
    name: str = ""
    args: tuple = ()
    error: str = ""
    recovered: bool = False   # parsed from a line of a statement that was broken as a whole

    @property
    def is_ground(self) -> bool:
        return self.kind == "fact" and not _has_var(self.args)


@dataclass
class ParsedFile:
    statements: list[Statement] = field(default_factory=list)
    trailing: str = ""        # unterminated text at the end (truncated output)
    repaired: int = 0         # statements ended by a line-final `);` (typo) and repaired as `).`

    def facts(self, name: str | None = None, arity: int | None = None) -> list[Statement]:
        return [s for s in self.statements if s.kind == "fact" and (name is None or s.name == name)
                and (arity is None or len(s.args) == arity)]

    @property
    def errors(self) -> list[Statement]:
        return [s for s in self.statements if s.kind == "error"]


class _Var(str):
    pass


def _has_var(x) -> bool:
    if isinstance(x, _Var):
        return True
    if isinstance(x, (list, tuple)):
        return any(_has_var(i) for i in x)
    if isinstance(x, Compound):
        return _has_var(x.args)
    return False


def _line_final_paren_semicolon(text: str, i: int, buf: list[str]) -> bool:
    """`fact(...);` at the end of a line (typo for `fact(...).`) in a non-rule statement."""
    if text[i] != ";":
        return False
    j = i + 1
    while j < len(text) and text[j] in " \t\r":
        j += 1
    if j < len(text) and text[j] != "\n":
        return False
    prev = "".join(buf).rstrip()
    return prev.endswith(")") and ":-" not in prev


def split_statements(text: str, repaired: list[int] | None = None) -> tuple[list[str], str]:
    """Split into statements. A line-final ``);`` at depth 0 outside a rule is treated as ``).`` (LLM typo seen in
    8 of Antony's 66 SEM_UFO files); without this the fact and the next one parse as a single ``;/2`` term and
    both silently disappear. Indices of such statements are appended to ``repaired``."""
    out, buf = [], []
    i, n = 0, len(text)
    depth = 0
    while i < n:
        ch = text[i]
        if ch in "'\"`":
            q = ch
            buf.append(ch)
            i += 1
            while i < n:
                c = text[i]
                buf.append(c)
                if c == "\\" and i + 1 < n:
                    buf.append(text[i + 1])
                    i += 2
                    continue
                if c == q:
                    if i + 1 < n and text[i + 1] == q:   # doubled quote escape
                        buf.append(q)
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            continue
        if ch == "%" :
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if ch == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        if depth == 0 and _line_final_paren_semicolon(text, i, buf):
            stmt = "".join(buf).strip()
            if stmt:
                if repaired is not None:
                    repaired.append(len(out))
                out.append(stmt)
            buf = []
            i += 1
            continue
        if ch == "." and depth == 0 and (i + 1 >= n or text[i + 1].isspace() or text[i + 1] == "%"):
            # avoid splitting decimals like 0.70 (digit.digit) — handled by the isspace check
            stmt = "".join(buf).strip()
            if stmt:
                out.append(stmt)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    return out, "".join(buf).strip()


_TOKEN = re.compile(r"""
    (?P<ws>\s+)
  | (?P<sq>'(?:[^'\\]|\\.|'')*')
  | (?P<dq>"(?:[^"\\]|\\.|"")*")
  | (?P<bq>`(?:[^`\\]|\\.)*`)
  | (?P<num>-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
  | (?P<var>[A-Z_][A-Za-z0-9_]*)
  | (?P<atom>[a-zà-ÿ][\w]*)
  | (?P<punct>[(),\[\]|{}])
  | (?P<sym>[+\-*/\\^<>=~:.?@#&$]+|!|;)
""", re.X)


def _tokens(s: str):
    pos = 0
    toks = []
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m:
            raise ValueError(f"bad char {s[pos]!r} at {pos}")
        pos = m.end()
        if m.lastgroup == "ws":
            continue
        toks.append((m.lastgroup, m.group()))
    return toks


def _unquote(tok: str) -> str:
    q = tok[0]
    body = tok[1:-1].replace(q + q, q)
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), body)


class _P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self, val=None):
        k, v = self.peek()
        if k is None or (val is not None and v != val):
            raise ValueError(f"expected {val!r} got {v!r}")
        self.i += 1
        return k, v

    def term(self):
        """Operator-tolerant: parse a primary, then swallow infix operator chains into a Compound."""
        left = self.primary()
        while True:
            k, v = self.peek()
            if k == "sym" and v not in (":-",):
                self.take()
                right = self.primary()
                left = Compound(v, (left, right))
            else:
                return left

    def primary(self):
        k, v = self.take()
        if k in ("sq",):
            name = _unquote(v)
            return self._maybe_compound(name)
        if k in ("dq", "bq"):
            return _unquote(v)
        if k == "num":
            return v
        if k == "var":
            return _Var(v)
        if k == "atom":
            return self._maybe_compound(v)
        if k == "sym" and v in ("-", "+", "\\+"):
            return Compound(v, (self.primary(),))
        if v == "[":
            items = []
            if self.peek()[1] == "]":
                self.take("]")
                return items
            while True:
                items.append(self.term())
                k2, v2 = self.take()
                if v2 == ",":
                    continue
                if v2 == "|":
                    items.append(self.term())
                    self.take("]")
                    return items
                if v2 == "]":
                    return items
                raise ValueError(f"bad list sep {v2!r}")
        if v == "(":
            t = self.args_until(")")
            return t[0] if len(t) == 1 else Compound(",", tuple(t))
        if v == "{":
            t = self.args_until("}")
            return Compound("{}", tuple(t))
        raise ValueError(f"unexpected {v!r}")

    def args_until(self, close):
        items = [self.term()]
        while True:
            k, v = self.take()
            if v == ",":
                items.append(self.term())
                continue
            if v == close:
                return items
            raise ValueError(f"expected , or {close} got {v!r}")

    def _maybe_compound(self, name):
        if self.i < len(self.t) and self.t[self.i] == ("punct", "("):
            self.take("(")
            if self.peek()[1] == ")":
                self.take(")")
                return Compound(name, ())
            return Compound(name, tuple(self.args_until(")")))
        return name


def parse_statement(stmt: str) -> Statement:
    s = stmt.strip()
    if s.startswith(":-") or s.startswith("?-"):
        return Statement(text=s, kind="directive")
    head = s
    kind = "fact"
    # top-level ':-' (rule) — find outside quotes/brackets
    m = _find_neck(s)
    if m is not None:
        head, kind = s[:m], "rule"
    try:
        p = _P(_tokens(head))
        t = p.term()
        if p.i != len(p.t):
            raise ValueError(f"trailing tokens after term: {p.t[p.i][1]!r}")
    except Exception as exc:
        return Statement(text=s, kind="error", error=str(exc)[:120])
    if isinstance(t, Compound):
        return Statement(text=s, kind=kind, name=t.name, args=t.args)
    if isinstance(t, str) and not isinstance(t, _Var):
        return Statement(text=s, kind=kind, name=t, args=())
    return Statement(text=s, kind="error", error="head is not callable")


def _find_neck(s: str) -> int | None:
    depth, i, n = 0, 0, len(s)
    while i < n:
        c = s[i]
        if c in "'\"`":
            q = c
            i += 1
            while i < n and s[i] != q:
                i += 2 if s[i] == "\\" else 1
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0 and s.startswith(":-", i):
            return i
        i += 1
    return None


_LINE_START = re.compile(r"\n(?=[a-z][A-Za-z0-9_]*\()")


def read_statements(text: str, recover: bool = True) -> ParsedFile:
    """Parse a Prolog text. With ``recover`` a statement that fails as a whole (typically an
    unterminated quoted string that swallowed the next lines) is re-split at line starts that look
    like ``name(``; pieces that parse are kept (``recovered=True``), the rest stay as errors."""
    rep: list[int] = []
    stmts, trailing = split_statements(text or "", rep)
    if recover and trailing and "\n" in trailing:
        # truncated output: the tail never closed; salvage the complete-looking lines in it
        stmts = stmts + [trailing]
    out: list[Statement] = []
    for raw in stmts:
        st = parse_statement(raw)
        if st.kind != "error" or not recover or "\n" not in raw:
            out.append(st)
            continue
        pieces = _LINE_START.split(raw)
        if len(pieces) == 1:
            out.append(st)
            continue
        for piece in pieces:
            piece = piece.strip()
            if piece.endswith("."):
                piece = piece[:-1]
            sub = parse_statement(piece)
            sub.recovered = sub.kind != "error"
            out.append(sub)
    return ParsedFile(statements=out, trailing=trailing, repaired=len(rep))


# ---------------------------------------------------------------- normalisation helpers

def norm(x) -> str:
    """Case/accent/separator-insensitive text key: 'Cláusula Décima-Segunda' -> 'clausula decima segunda'."""
    if isinstance(x, list):
        return " | ".join(norm(i) for i in x)
    if isinstance(x, Compound):
        return f"{x.name}({','.join(norm(a) for a in x.args)})"
    s = unicodedata.normalize("NFKD", str(x))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.strip()


def tokens(x) -> set[str]:
    return {t for t in norm(x).split() if len(t) > 2}


def jaccard(a, b) -> float:
    A, B = tokens(a), tokens(b)
    if not A and not B:
        return 1.0
    return len(A & B) / len(A | B) if (A | B) else 0.0


_ORD = {
    "primeira": 1, "segunda": 2, "terceira": 3, "quarta": 4, "quinta": 5, "sexta": 6, "setima": 7,
    "oitava": 8, "nona": 9, "decima": 10, "vigesima": 20, "trigesima": 30, "unica": 1,
}


def clause_ordinal(*texts) -> int | None:
    """'CLÁUSULA DÉCIMA SEGUNDA – ...' or 'clausula_decima_segunda_x' -> 12. None if not found."""
    for t in texts:
        if not t:
            continue
        words = norm(t).split()
        if not words:
            continue
        try:
            k = words.index("clausula")
        except ValueError:
            continue
        val, seen = 0, False
        for w in words[k + 1:k + 4]:
            if w in _ORD:
                val += _ORD[w]
                seen = True
            elif w.isdigit() and not seen:
                return int(w)
            else:
                break
        if seen:
            return val
    return None
