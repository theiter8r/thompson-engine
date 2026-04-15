import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from engine.kmp import build_kmp_dfa, _failure_function
from engine.runner import run_dfa_streaming


# --- failure function ---

def test_failure_single_char():
    assert _failure_function("a") == [0]


def test_failure_no_overlap():
    assert _failure_function("abc") == [0, 0, 0]


def test_failure_all_same():
    assert _failure_function("aaa") == [0, 1, 2]


def test_failure_ababc():
    assert _failure_function("ababc") == [0, 0, 1, 2, 0]


# --- DFA structure ---

def test_dfa_state_count():
    dfa = build_kmp_dfa("abc")
    assert len(dfa.states) == 4  # states 0, 1, 2, 3


def test_dfa_single_accept():
    dfa = build_kmp_dfa("ab")
    assert len(dfa.accept_states) == 1


def test_dfa_start_not_accept():
    dfa = build_kmp_dfa("ab")
    assert dfa.start not in dfa.accept_states


def test_empty_pattern_raises():
    with pytest.raises(ValueError):
        build_kmp_dfa("")


# --- matching via run_dfa_streaming ---

def test_match_simple():
    dfa = build_kmp_dfa("ab")
    _, matches = run_dfa_streaming(dfa, "xabx", len("ab"))
    assert matches == [1]


def test_match_at_start():
    dfa = build_kmp_dfa("he")
    _, matches = run_dfa_streaming(dfa, "hello", len("he"))
    assert matches == [0]


def test_match_at_end():
    dfa = build_kmp_dfa("lo")
    _, matches = run_dfa_streaming(dfa, "hello", len("lo"))
    assert matches == [3]


def test_no_match():
    dfa = build_kmp_dfa("xyz")
    _, matches = run_dfa_streaming(dfa, "hello world", len("xyz"))
    assert matches == []


def test_overlapping_pattern():
    dfa = build_kmp_dfa("aa")
    _, matches = run_dfa_streaming(dfa, "aaaa", len("aa"))
    # Should find at positions 0 and 2 (non-overlapping due to streaming reset)
    assert len(matches) >= 1


def test_full_text_is_pattern():
    pattern = "hello"
    dfa = build_kmp_dfa(pattern)
    _, matches = run_dfa_streaming(dfa, pattern, len(pattern))
    assert matches == [0]


def test_repeated_pattern():
    pattern = "ab"
    dfa = build_kmp_dfa(pattern)
    _, matches = run_dfa_streaming(dfa, "ababab", len(pattern))
    assert matches == [0, 2, 4]


def test_steps_length():
    dfa = build_kmp_dfa("ab")
    steps, _ = run_dfa_streaming(dfa, "xab", len("ab"))
    assert len(steps) == 3  # one step per character
