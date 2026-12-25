import pytest

from arisan_circle import Circle, Member

XLM = 10_000_000


def make_circle(n=3, contribution=5 * XLM):
    members = [Member(name, f"G{name.upper()}") for name in
               ["Ani", "Budi", "Citra", "Dedi"][:n]]
    return Circle("Keluarga", members, contribution)


def test_pot_and_rotation():
    c = make_circle()
    assert c.pot_stroops == 15 * XLM
    assert c.total_rounds == 3
    assert [c.recipient_for_round(r).name for r in (1, 2, 3)] == \
        ["Ani", "Budi", "Citra"]


def test_full_cycle_everyone_gets_pot_once():
    c = make_circle()
    for r in (1, 2, 3):
        for m in c.members:
            c.record_contribution(r, m.name, tx_hash=f"tx-{r}-{m.name}")
        assert c.round_complete(r)
        payout = c.record_payout(r, tx_hash=f"pay-{r}")
        assert payout.amount_stroops == c.pot_stroops
    assert c.is_finished()
    assert {p.member for p in c.payouts} == {"Ani", "Budi", "Citra"}


def test_payout_blocked_until_all_contribute():
    c = make_circle()
    c.record_contribution(1, "Ani")
    c.record_contribution(1, "Budi")
    assert c.missing_contributors(1) == ["Citra"]
    with pytest.raises(ValueError, match="incomplete"):
        c.record_payout(1)


def test_double_contribution_and_double_payout_rejected():
    c = make_circle()
    c.record_contribution(1, "Ani")
    with pytest.raises(ValueError, match="already contributed"):
        c.record_contribution(1, "Ani")
    c.record_contribution(1, "Budi")
    c.record_contribution(1, "Citra")
    c.record_payout(1)
    with pytest.raises(ValueError, match="already paid"):
        c.record_payout(1)


def test_validation():
    with pytest.raises(ValueError):
        Circle("X", [Member("Solo", "G1")], XLM)
    with pytest.raises(ValueError):
        make_circle().recipient_for_round(4)
    with pytest.raises(ValueError):
        make_circle().record_contribution(1, "Stranger")


def test_memo_binds_circle_round_member():
    c = make_circle()
    memo = c.memo_for(1, "Ani")
    assert len(memo) == 32
    assert memo == c.memo_for(1, "Ani")
    assert memo != c.memo_for(2, "Ani")
    assert memo != c.memo_for(1, "Budi")
