from __future__ import annotations
from models import DFA, State


def _failure_function(pattern: str) -> list[int]:
    """Compute KMP failure function (partial match table)."""
    n = len(pattern)
    fail = [0] * n
    k = 0
    for i in range(1, n):
        while k > 0 and pattern[k] != pattern[i]:
            k = fail[k - 1]
        if pattern[k] == pattern[i]:
            k += 1
        fail[i] = k
    return fail


def build_kmp_dfa(pattern: str) -> DFA:
    """
    Build a DFA directly from the KMP failure function for literal pattern matching.

    States are frozenset[State] wrappers (state i = matched i characters of pattern).
    The DFA has len(pattern)+1 states: 0..len(pattern), where state len(pattern) is accept.
    Transitions for every character in the pattern alphabet are fully defined.
    """
    if not pattern:
        raise ValueError("Pattern cannot be empty")

    n = len(pattern)
    fail = _failure_function(pattern)
    alphabet = set(pattern)

    # Create State objects: state i means we've matched i characters of pattern
    raw_states = [State(id=i, is_accept=(i == n)) for i in range(n + 1)]
    # Wrap in frozenset to match DFA type contract
    dfa_states = [frozenset({s}) for s in raw_states]

    transitions: dict[tuple[frozenset[State], str], frozenset[State]] = {}

    for i in range(n + 1):
        for ch in alphabet:
            # From accept state (i==n), fall back via fail[n-1] before scanning
            k = i if i < n else fail[n - 1]
            while k > 0 and pattern[k] != ch:
                k = fail[k - 1]
            if pattern[k] == ch:
                k += 1
            transitions[(dfa_states[i], ch)] = dfa_states[k]

    return DFA(
        states=set(dfa_states),
        start=dfa_states[0],
        accept_states={dfa_states[n]},
        transitions=transitions,
    )
