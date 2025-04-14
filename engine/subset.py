from __future__ import annotations
from models import State, NFA, DFA


def epsilon_closure(
    states: frozenset[State],
    transitions: dict[tuple[State, str | None], set[State]],
) -> frozenset[State]:
    """Return all states reachable from `states` via zero or more epsilon transitions."""
    closure: set[State] = set(states)
    stack = list(states)
    while stack:
        s = stack.pop()
        for t in transitions.get((s, None), set()):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return frozenset(closure)


def _move(
    states: frozenset[State],
    symbol: str,
    transitions: dict[tuple[State, str | None], set[State]],
) -> frozenset[State]:
    """Return all states reachable from `states` by consuming `symbol`."""
    result: set[State] = set()
    for s in states:
        result |= transitions.get((s, symbol), set())
    return frozenset(result)


def _alphabet(nfa: NFA) -> set[str]:
    return {sym for (_, sym) in nfa.transitions if sym is not None}


def nfa_to_dfa(nfa: NFA) -> DFA:
    """Convert NFA to DFA using the subset (powerset) construction."""
    alphabet = _alphabet(nfa)
    start_closure = epsilon_closure(frozenset({nfa.start}), nfa.transitions)

    dfa_states: set[frozenset[State]] = {start_closure}
    unprocessed: list[frozenset[State]] = [start_closure]
    dfa_transitions: dict[tuple[frozenset[State], str], frozenset[State]] = {}
    accept_states: set[frozenset[State]] = set()

    if any(s.is_accept for s in start_closure):
        accept_states.add(start_closure)

    while unprocessed:
        current = unprocessed.pop()
        for symbol in sorted(alphabet):  # sorted for determinism
            reached = epsilon_closure(_move(current, symbol, nfa.transitions), nfa.transitions)
            if not reached:
                continue
            dfa_transitions[(current, symbol)] = reached
            if reached not in dfa_states:
                dfa_states.add(reached)
                unprocessed.append(reached)
                if any(s.is_accept for s in reached):
                    accept_states.add(reached)

    return DFA(
        states=dfa_states,
        start=start_closure,
        accept_states=accept_states,
        transitions=dfa_transitions,
    )
