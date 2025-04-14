from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class State:
    id: int
    is_accept: bool = False

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, State) and self.id == other.id


@dataclass
class NFA:
    states: set[State]
    start: State
    accept: State
    transitions: dict[tuple[State, str | None], set[State]]

    def add_transition(self, from_state: State, symbol: str | None, to_state: State) -> None:
        key = (from_state, symbol)
        if key not in self.transitions:
            self.transitions[key] = set()
        self.transitions[key].add(to_state)


@dataclass
class DFA:
    states: set[frozenset[State]]
    start: frozenset[State]
    accept_states: set[frozenset[State]]
    transitions: dict[tuple[frozenset[State], str], frozenset[State]]
