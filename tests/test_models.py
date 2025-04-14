from models import State, NFA, DFA


def test_state_equality_based_on_id():
    s1 = State(id=0, is_accept=False)
    s2 = State(id=0, is_accept=True)
    assert s1 == s2  # equality uses id only


def test_state_hashable_by_id():
    s1 = State(id=0)
    s2 = State(id=0, is_accept=True)
    assert hash(s1) == hash(s2)
    d = {s1: "x"}
    assert d[s2] == "x"


def test_state_usable_in_frozenset():
    s = State(id=1)
    fs = frozenset({s})
    assert s in fs


def test_nfa_add_transition():
    s0 = State(id=0)
    s1 = State(id=1, is_accept=True)
    nfa = NFA(states={s0, s1}, start=s0, accept=s1, transitions={})
    nfa.add_transition(s0, "a", s1)
    assert s1 in nfa.transitions[(s0, "a")]


def test_nfa_add_epsilon_transition():
    s0 = State(id=0)
    s1 = State(id=1, is_accept=True)
    nfa = NFA(states={s0, s1}, start=s0, accept=s1, transitions={})
    nfa.add_transition(s0, None, s1)
    assert s1 in nfa.transitions[(s0, None)]


def test_dfa_instantiates():
    s = State(id=0)
    fs = frozenset({s})
    dfa = DFA(states={fs}, start=fs, accept_states={fs}, transitions={})
    assert dfa.start == fs
