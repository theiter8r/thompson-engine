from engine.thompson import build_nfa
from engine.subset import nfa_to_dfa
from engine.runner import run_dfa_anchored, run_dfa_streaming
from models import State


def _dfa(pattern):
    return nfa_to_dfa(build_nfa(pattern))


def test_anchored_finds_literal_match():
    dfa = _dfa("a")
    _, matches = run_dfa_anchored(dfa, "bab")
    assert matches == [1]


def test_anchored_finds_multiple_matches():
    dfa = _dfa("a")
    _, matches = run_dfa_anchored(dfa, "aba")
    assert matches == [0, 2]


def test_anchored_no_match_returns_empty():
    dfa = _dfa("z")
    _, matches = run_dfa_anchored(dfa, "abc")
    assert matches == []


def test_anchored_steps_contain_pos_char_state_accept():
    dfa = _dfa("a")
    steps, _ = run_dfa_anchored(dfa, "a")
    assert len(steps) == 1
    pos, char, dfa_state, is_accept = steps[0]
    assert pos == 0
    assert char == "a"
    assert isinstance(dfa_state, frozenset)
    assert is_accept is True


def test_anchored_alternation_matches_both():
    dfa = _dfa("a|b")
    _, matches = run_dfa_anchored(dfa, "ab")
    assert 0 in matches
    assert 1 in matches


def test_anchored_star_matches_empty_prefix():
    # a* matches empty string, so start is accept state
    dfa = _dfa("a*")
    _, matches = run_dfa_anchored(dfa, "b")
    # a* matches empty string at position 0 (start is accept state)
    assert 0 in matches


def test_streaming_literal_match():
    from engine.kmp import build_kmp_dfa
    dfa = build_kmp_dfa("ab")
    _, matches = run_dfa_streaming(dfa, "xaby", pattern_len=2)
    assert matches == [1]


def test_streaming_multiple_matches():
    from engine.kmp import build_kmp_dfa
    dfa = build_kmp_dfa("ab")
    _, matches = run_dfa_streaming(dfa, "ababab", pattern_len=2)
    assert matches == [0, 2, 4]


def test_streaming_no_match():
    from engine.kmp import build_kmp_dfa
    dfa = build_kmp_dfa("xy")
    _, matches = run_dfa_streaming(dfa, "abc", pattern_len=2)
    assert matches == []


def test_streaming_steps_length_equals_text_length():
    from engine.kmp import build_kmp_dfa
    dfa = build_kmp_dfa("a")
    steps, _ = run_dfa_streaming(dfa, "aaa", pattern_len=1)
    assert len(steps) == 3
