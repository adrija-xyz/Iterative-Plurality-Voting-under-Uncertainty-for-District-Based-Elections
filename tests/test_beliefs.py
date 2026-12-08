from districtld import belief_box, belief_range, plurality_winner


def test_belief_range_inward_rounding():
    assert belief_range(5, 0.0) == (5, 5)
    assert belief_range(5, 0.25) == (4, 6)
    assert belief_range(2, 0.5) == (2, 3)
    assert belief_range(4, 0.5) == (3, 6)


def test_zero_is_exact_and_positive_never_zero():
    for r in (0, 0.5, 1, 3, 10):
        assert belief_range(0, r) == (0, 0)
        assert belief_range(1, r)[0] == 1


def test_breakpoints():
    # a count s >= 2 can be believed higher iff r >= 1/s, lower iff r >= 1/(s-1)
    for s in range(2, 8):
        assert belief_range(s, 1 / s - 1e-6)[1] == s
        assert belief_range(s, 1 / s)[1] == s + 1
        assert belief_range(s, 1 / (s - 1) - 1e-6)[0] == s
        assert belief_range(s, 1 / (s - 1))[0] == s - 1


def test_box_is_a_product():
    assert sorted(belief_box((2, 0, 1), 0.5)) == [(2, 0, 1), (3, 0, 1)]


def test_plurality_tie_order():
    assert plurality_winner((2, 2, 1), (1, 0, 2)) == 1
    assert plurality_winner((2, 3, 1), (0, 1, 2)) == 1
