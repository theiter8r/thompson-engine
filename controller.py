from __future__ import annotations
from dataclasses import dataclass
from engine.thompson import build_nfa
from engine.subset import nfa_to_dfa
from engine.kmp import build_kmp_dfa
from engine.runner import StepTuple, run_dfa_anchored, run_dfa_streaming
from models import DFA


@dataclass
class SearchResult:
    steps: list[StepTuple]
    match_positions: list[int]
    mode: str  # "regex" or "literal"
    pattern: str
    text: str


def search_regex(pattern: str, text: str) -> SearchResult:
    """
    Run regex pattern against text using Thompson NFA -> DFA -> anchored runner.

    Raises ValueError if pattern is invalid.
    """
    nfa = build_nfa(pattern)
    dfa = nfa_to_dfa(nfa)
    steps, matches = run_dfa_anchored(dfa, text)
    return SearchResult(
        steps=steps,
        match_positions=matches,
        mode="regex",
        pattern=pattern,
        text=text,
    )


def search_literal(pattern: str, text: str) -> SearchResult:
    """
    Run literal pattern against text using KMP DFA -> streaming runner.

    Raises ValueError if pattern is empty.
    """
    dfa = build_kmp_dfa(pattern)
    steps, matches = run_dfa_streaming(dfa, text, len(pattern))
    return SearchResult(
        steps=steps,
        match_positions=matches,
        mode="literal",
        pattern=pattern,
        text=text,
    )


def validate_pattern(pattern: str, mode: str) -> str | None:
    """
    Validate pattern without running search.

    Returns None on success, or an error message string on failure.
    """
    if not pattern:
        return "Pattern cannot be empty"
    if mode == "regex":
        try:
            build_nfa(pattern)
        except ValueError as e:
            return str(e)
    return None
