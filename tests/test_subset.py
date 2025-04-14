from engine.thompson import build_nfa
from engine.subset import nfa_to_dfa, epsilon_closure


def test_epsilon_closure_includes_start():
    nfa = build_nfa("a")
    closure = epsilon_closure(frozenset({nfa.start}), nfa.transitions)
    assert nfa.start in closure


def test_epsilon_closure_follows_epsilon_edges():
    nfa = build_nfa("a*")
    # star adds epsilon from new_start to n.start; closure should follow it
    closure = epsilon_closure(frozenset({nfa.start}), nfa.transitions)
    assert len(closure) > 1


def test_dfa_from_literal_has_transitions():
    nfa = build_nfa("a")
    dfa = nfa_to_dfa(nfa)
    assert any(sym == "a" for (_, sym) in dfa.transitions)


def test_dfa_has_no_epsilon_transitions():
    nfa = build_nfa("a|b")
    dfa = nfa_to_dfa(nfa)
    for (_, sym) in dfa.transitions:
        assert sym is not None


def test_dfa_from_alternation_accepts_both():
    nfa = build_nfa("a|b")
    dfa = nfa_to_dfa(nfa)
    # Both 'a' and 'b' transitions should exist from start
    from_start = {sym for (state, sym) in dfa.transitions if state == dfa.start}
    assert "a" in from_start
    assert "b" in from_start


def test_dfa_accept_states_nonempty():
    nfa = build_nfa("ab")
    dfa = nfa_to_dfa(nfa)
    assert len(dfa.accept_states) > 0


def test_dfa_start_not_accept_for_plain_concat():
    nfa = build_nfa("ab")
    dfa = nfa_to_dfa(nfa)
    assert dfa.start not in dfa.accept_states


def test_dfa_start_is_accept_for_star():
    # a* matches empty string, so start state must be an accept state
    nfa = build_nfa("a*")
    dfa = nfa_to_dfa(nfa)
    assert dfa.start in dfa.accept_states
