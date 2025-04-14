import pytest
from engine.thompson import build_nfa


def _symbols(nfa):
    return {sym for (_, sym) in nfa.transitions if sym is not None}


def _has_epsilon(nfa):
    return any(sym is None for (_, sym) in nfa.transitions)


def test_literal_has_correct_symbol():
    nfa = build_nfa("a")
    assert _symbols(nfa) == {"a"}


def test_literal_accept_state_is_marked():
    nfa = build_nfa("a")
    assert nfa.accept.is_accept is True


def test_literal_start_is_not_accept():
    nfa = build_nfa("a")
    assert nfa.start.is_accept is False


def test_concatenation_has_both_symbols():
    nfa = build_nfa("ab")
    assert "a" in _symbols(nfa)
    assert "b" in _symbols(nfa)


def test_alternation_has_both_symbols():
    nfa = build_nfa("a|b")
    assert "a" in _symbols(nfa)
    assert "b" in _symbols(nfa)


def test_alternation_has_epsilon_transitions():
    nfa = build_nfa("a|b")
    assert _has_epsilon(nfa)


def test_star_has_epsilon_transitions():
    nfa = build_nfa("a*")
    assert _has_epsilon(nfa)


def test_plus_has_epsilon_transitions():
    nfa = build_nfa("a+")
    assert _has_epsilon(nfa)


def test_question_has_epsilon_transitions():
    nfa = build_nfa("a?")
    assert _has_epsilon(nfa)


def test_grouped_pattern():
    nfa = build_nfa("(ab)+")
    assert "a" in _symbols(nfa)
    assert "b" in _symbols(nfa)
    assert _has_epsilon(nfa)


def test_unmatched_open_paren_raises():
    with pytest.raises(ValueError, match="Expected '\\)'"):
        build_nfa("(ab")


def test_dangling_star_raises():
    with pytest.raises(ValueError):
        build_nfa("*a")


def test_empty_pattern_raises():
    with pytest.raises(ValueError):
        build_nfa("")
