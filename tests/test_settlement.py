import pytest

from mahjong.scoring import discard_score
from mahjong.settlement import WinMethod, settle_check_call, settle_gang, settle_win


def test_discard_win_charges_only_discarder() -> None:
    payments = settle_win(1, 2, WinMethod.DISCARD, [0, 1, 2, 3], discarder=2)
    assert payments[0].payer == 2
    assert payments[0].receiver == 1
    assert payments[0].points == 4


def test_self_draw_charges_each_active_opponent() -> None:
    payments = settle_win(1, 1, WinMethod.SELF_DRAW, [0, 1, 2])
    assert {(payment.payer, payment.points) for payment in payments} == {(0, 4), (2, 4)}


def test_failed_qinghu_adds_two_fan_to_discard_payment() -> None:
    payments = settle_win(1, 1, WinMethod.DISCARD, [0, 1, 2, 3], discarder=2, qinghu_failure_extra_fan=True)
    assert payments[0].points == discard_score(3)


def test_gang_charges_players_active_at_that_time() -> None:
    payments = settle_gang(0, [0, 1, 3])
    assert {(payment.payer, payment.points) for payment in payments} == {(1, 2), (3, 2)}


def test_check_call_non_listeners_pay_each_listener() -> None:
    payments = settle_check_call({0: None, 1: 2, 2: None, 3: 1})
    assert {(payment.payer, payment.receiver, payment.points) for payment in payments} == {
        (0, 1, 4), (0, 3, 2), (2, 1, 4), (2, 3, 2)
    }


def test_zero_fan_self_draw_is_not_allowed() -> None:
    with pytest.raises(ValueError):
        settle_win(0, 0, WinMethod.SELF_DRAW, [0, 1, 2, 3])


def test_rob_kong_requires_the_kong_player() -> None:
    with pytest.raises(ValueError):
        settle_win(0, 1, WinMethod.ROB_KONG, [0, 1, 2, 3])
