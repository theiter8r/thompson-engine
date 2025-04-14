from __future__ import annotations
from models import DFA, State

# (position, char, dfa_state, is_accept)
StepTuple = tuple[int, str, frozenset[State], bool]


def run_dfa_anchored(dfa: DFA, text: str) -> tuple[list[StepTuple], list[int]]:
    """
    Try DFA from each start position in text (substring matching for regex DFAs).

    Returns (steps, match_start_positions).
    A match is recorded at `start` when the DFA reaches an accept state.
    The DFA may be incomplete (no dead state) — missing transitions are treated as rejection.
    """
    steps: list[StepTuple] = []
    matches: list[int] = []
    for start in range(len(text)):
        current = dfa.start
        # Check if start state itself is accept (e.g. a* matches empty string)
        if dfa.start in dfa.accept_states and start not in matches:
            matches.append(start)
            continue
        for pos in range(start, len(text)):
            char = text[pos]
            next_state = dfa.transitions.get((current, char))
            if next_state is None:
                break
            current = next_state
            is_accept = current in dfa.accept_states
            steps.append((pos, char, current, is_accept))
            if is_accept:
                matches.append(start)
                break
    return steps, matches


def run_dfa_streaming(
    dfa: DFA, text: str, pattern_len: int
) -> tuple[list[StepTuple], list[int]]:
    """
    Single-pass DFA run for KMP-style literal pattern matching.

    Returns (steps, match_start_positions).
    Match start is computed as `pos - pattern_len + 1` when accept state is reached.
    """
    steps: list[StepTuple] = []
    matches: list[int] = []
    current = dfa.start
    for pos, char in enumerate(text):
        next_state = dfa.transitions.get((current, char))
        if next_state is None:
            current = dfa.start
            next_state = dfa.transitions.get((current, char))
        current = next_state if next_state is not None else dfa.start
        is_accept = current in dfa.accept_states
        steps.append((pos, char, current, is_accept))
        if is_accept:
            matches.append(pos - pattern_len + 1)
    return steps, matches
