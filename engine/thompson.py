from __future__ import annotations
from models import State, NFA


class ThompsonBuilder:
    def __init__(self) -> None:
        self._next_id = 0

    def _new_state(self, is_accept: bool = False) -> State:
        s = State(id=self._next_id, is_accept=is_accept)
        self._next_id += 1
        return s

    def _literal(self, char: str) -> NFA:
        s0 = self._new_state()
        s1 = self._new_state(is_accept=True)
        return NFA(states={s0, s1}, start=s0, accept=s1, transitions={(s0, char): {s1}})

    def _concatenate(self, n1: NFA, n2: NFA) -> NFA:
        n1.accept.is_accept = False
        transitions = dict(n1.transitions)
        for k, v in n2.transitions.items():
            transitions.setdefault(k, set()).update(v)
        transitions.setdefault((n1.accept, None), set()).add(n2.start)
        return NFA(
            states=n1.states | n2.states,
            start=n1.start,
            accept=n2.accept,
            transitions=transitions,
        )

    def _alternate(self, n1: NFA, n2: NFA) -> NFA:
        n1.accept.is_accept = False
        n2.accept.is_accept = False
        new_start = self._new_state()
        new_accept = self._new_state(is_accept=True)
        transitions = dict(n1.transitions)
        for k, v in n2.transitions.items():
            transitions.setdefault(k, set()).update(v)
        transitions[(new_start, None)] = {n1.start, n2.start}
        transitions.setdefault((n1.accept, None), set()).add(new_accept)
        transitions.setdefault((n2.accept, None), set()).add(new_accept)
        return NFA(
            states=n1.states | n2.states | {new_start, new_accept},
            start=new_start,
            accept=new_accept,
            transitions=transitions,
        )

    def _star(self, n: NFA) -> NFA:
        n.accept.is_accept = False
        new_start = self._new_state()
        new_accept = self._new_state(is_accept=True)
        transitions = dict(n.transitions)
        transitions[(new_start, None)] = {n.start, new_accept}
        transitions.setdefault((n.accept, None), set()).update({n.start, new_accept})
        return NFA(
            states=n.states | {new_start, new_accept},
            start=new_start,
            accept=new_accept,
            transitions=transitions,
        )

    def _plus(self, n: NFA) -> NFA:
        n.accept.is_accept = False
        new_accept = self._new_state(is_accept=True)
        transitions = dict(n.transitions)
        transitions.setdefault((n.accept, None), set()).update({n.start, new_accept})
        return NFA(
            states=n.states | {new_accept},
            start=n.start,
            accept=new_accept,
            transitions=transitions,
        )

    def _question(self, n: NFA) -> NFA:
        n.accept.is_accept = False
        new_start = self._new_state()
        new_accept = self._new_state(is_accept=True)
        transitions = dict(n.transitions)
        transitions[(new_start, None)] = {n.start, new_accept}
        transitions.setdefault((n.accept, None), set()).add(new_accept)
        return NFA(
            states=n.states | {new_start, new_accept},
            start=new_start,
            accept=new_accept,
            transitions=transitions,
        )

    def build(self, pattern: str) -> NFA:
        if not pattern:
            raise ValueError("Pattern cannot be empty")
        parser = _Parser(pattern, self)
        nfa = parser.parse()
        return nfa


class _Parser:
    def __init__(self, pattern: str, builder: ThompsonBuilder) -> None:
        self._pattern = pattern
        self._pos = 0
        self._b = builder

    def _peek(self) -> str | None:
        return self._pattern[self._pos] if self._pos < len(self._pattern) else None

    def _consume(self, expected: str | None = None) -> str:
        ch = self._peek()
        if ch is None:
            if expected is not None:
                raise ValueError(f"Expected '{expected}', got end of pattern")
            raise ValueError("Unexpected end of pattern")
        if expected is not None and ch != expected:
            raise ValueError(f"Expected '{expected}', got '{ch}' at position {self._pos}")
        self._pos += 1
        return ch

    def parse(self) -> NFA:
        nfa = self._parse_expr()
        if self._peek() is not None:
            raise ValueError(f"Unexpected '{self._peek()}' at position {self._pos}")
        return nfa

    def _parse_expr(self) -> NFA:
        left = self._parse_term()
        while self._peek() == "|":
            self._consume("|")
            right = self._parse_term()
            left = self._b._alternate(left, right)
        return left

    def _parse_term(self) -> NFA:
        result: NFA | None = None
        while self._peek() not in (None, "|", ")"):
            factor = self._parse_factor()
            result = factor if result is None else self._b._concatenate(result, factor)
        if result is None:
            raise ValueError(f"Empty term at position {self._pos}")
        return result

    def _parse_factor(self) -> NFA:
        atom = self._parse_atom()
        ch = self._peek()
        if ch == "*":
            self._consume("*")
            return self._b._star(atom)
        if ch == "+":
            self._consume("+")
            return self._b._plus(atom)
        if ch == "?":
            self._consume("?")
            return self._b._question(atom)
        return atom

    def _parse_atom(self) -> NFA:
        ch = self._peek()
        if ch is None or ch in ("|", ")", "*", "+", "?"):
            raise ValueError(f"Expected atom at position {self._pos}, got '{ch}'")
        if ch == "(":
            self._consume("(")
            nfa = self._parse_expr()
            self._consume(")")
            return nfa
        self._consume()
        return self._b._literal(ch)


def build_nfa(pattern: str) -> NFA:
    """Build an NFA from a regex pattern string using Thompson's construction."""
    return ThompsonBuilder().build(pattern)
