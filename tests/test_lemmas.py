"""Brute-force checks of the structural results in the notes, on random views,
under both fixed tie orders and neutral tie-breaking."""
from districtld import (
    alpha_dominates,
    district_maps,
    district_states,
    ld_set,
    seat_relation,
    w_dist,
)
from districtld.dominance import alpha_beats, alpha_beats_direct


def ld_moves(view):
    for a in range(view.m):
        for a2 in ld_set(view, a):
            yield a, a2


def test_fact1_vote_gives_seat_to_itself_or_leader(views):
    for v in views:
        Wd = w_dist(v)
        for st in district_states(v):
            for x in range(v.m):
                assert st.seat_for_vote[x] in (x, st.leader)
                if x not in Wd:
                    assert st.seat_for_vote[x] == st.leader


def test_fact2_decomposition(views):
    for v in views:
        for x in range(v.m):
            for y in range(v.m):
                assert alpha_beats(v, x, y) == alpha_beats_direct(v, x, y)


def test_dominance_is_a_strict_partial_order(views):
    for v in views:
        m = v.m
        for x in range(m):
            assert not alpha_dominates(v, x, x)
            for y in range(m):
                for z in range(m):
                    if alpha_dominates(v, x, y) and alpha_dominates(v, y, z):
                        assert alpha_dominates(v, x, z)


def test_ld_move_exists_iff_current_vote_is_dominated(views):
    for v in views:
        for a in range(v.m):
            dominated = any(alpha_dominates(v, y, a) for y in range(v.m))
            assert bool(ld_set(v, a)) == dominated


def test_pivot_lemma(views):
    """Lemma 2 (district tier): two deliverable parties are deliverable in one common state."""
    for v in views:
        Wd = sorted(w_dist(v))
        for b in Wd:
            for c in Wd:
                assert any(f[b] == b and f[c] == c for f in district_maps(v))


def test_lemma3(views):
    for v in views:
        seat, Wd = seat_relation(v), w_dist(v)
        for a, a2 in ld_moves(v):
            for st in district_states(v):
                f, D0 = st.seat_for_vote, st.leader
                # general form
                assert not seat[f[a]][f[a2]]
                # (A) a hopeless
                if a not in Wd and f[a2] == a2:
                    assert not seat[D0][a2]
                # (B) a' hopeless
                if a2 not in Wd and f[a] == a:
                    assert not seat[a][D0]
            # (C) both deliverable
            if a in Wd and a2 in Wd:
                assert not seat[a][a2]


def test_lemma4(views):
    for v in views:
        seat, Wd = seat_relation(v), w_dist(v)
        states = list(district_states(v))
        for a, a2 in ld_moves(v):
            # (i) at least one endpoint is deliverable
            assert a in Wd or a2 in Wd
            # (ii) some state where the new seat is seat-better than the old one
            assert any(seat[s.seat_for_vote[a2]][s.seat_for_vote[a]] for s in states)
            # (iii) deserting a hopeless vote
            if a not in Wd:
                assert any(s.seat_for_vote[a2] == a2 and seat[a2][s.leader] for s in states)
            # (iv) stepping aside to a hopeless vote
            if a2 not in Wd:
                assert any(s.seat_for_vote[a] == a and seat[s.leader][a] for s in states)


def test_equivalent_or_tradeoff_inside_D(views):
    """Two elements of an LD set either give the same winner everywhere or trade off."""
    for v in views:
        for a in range(v.m):
            D = ld_set(v, a)
            for y in D:
                for z in D:
                    if y != z:
                        assert alpha_beats(v, y, z) == alpha_beats(v, z, y)
