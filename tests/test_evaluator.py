import pytest

from mahjong.evaluator import EvaluationContext, WinningType, evaluate_hand
from mahjong.hands import Hand
from mahjong.patterns import Fan
from mahjong.settlement import WinMethod
from mahjong.tiles import Suit, Tile


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_evaluate_hand_returns_no_win_without_fans() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TONG, 4), t(Suit.TONG, 5), t(Suit.TONG, 6),
        t(Suit.TONG, 7), t(Suit.TONG, 8), t(Suit.TONG, 9),
        t(Suit.TIAO, 1), t(Suit.TIAO, 2),
    ])
    result = evaluate_hand(hand)
    assert not result.is_win
    assert result.winning_type is WinningType.NONE
    assert result.total_fan == 0
    assert result.fans == ()


def test_evaluate_standard_hand_and_accumulate_static_fans() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 5), t(Suit.TONG, 5), t(Suit.TONG, 5),
        t(Suit.TIAO, 8), t(Suit.TIAO, 8), t(Suit.TIAO, 8),
        t(Suit.TONG, 8), t(Suit.TONG, 8),
    ])
    result = evaluate_hand(hand)
    assert result.is_win
    assert result.winning_type is WinningType.STANDARD
    assert Fan.JIANG_DUI in result.fans
    assert result.total_fan == 3


def test_evaluate_qinghu_and_clean_long_qing() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4), t(Suit.TONG, 6), t(Suit.TONG, 6),
        t(Suit.TONG, 8), t(Suit.TONG, 8), t(Suit.TONG, 9),
    ])
    result = evaluate_hand(
        hand,
        EvaluationContext(
            win_method=WinMethod.SELF_DRAW,
            qinghu_discard=t(Suit.TONG, 9),
        ),
    )
    assert result.is_win
    assert result.winning_type is WinningType.LONG_QING
    assert {Fan.LONG_QING, Fan.QING_YI_SE} <= set(result.fans)
    assert result.total_fan == 6


@pytest.mark.parametrize("method", [WinMethod.DISCARD, WinMethod.ROB_KONG])
def test_qinghu_can_only_win_by_self_draw(method: WinMethod) -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4), t(Suit.TONG, 6), t(Suit.TONG, 6),
        t(Suit.TONG, 8), t(Suit.TONG, 8), t(Suit.TONG, 9),
    ])

    result = evaluate_hand(
        hand,
        EvaluationContext(win_method=method, qinghu_discard=t(Suit.TONG, 9)),
    )

    assert not result.is_win
    assert result.winning_type is WinningType.NONE


def test_event_context_adds_only_explicit_event_fans() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 5), t(Suit.TONG, 5), t(Suit.TONG, 5),
        t(Suit.TIAO, 8), t(Suit.TIAO, 8), t(Suit.TIAO, 8),
        t(Suit.TONG, 8), t(Suit.TONG, 8),
    ])
    result = evaluate_hand(hand, EvaluationContext(
        win_method=WinMethod.SELF_DRAW,
        gang_just_occurred=True,
        reported_hu=True,
        last_wall_tile=True,
    ))
    assert {Fan.GANG_SHANG_HUA, Fan.BAO_HU, Fan.HAI_DI_LAO_YUE} <= set(result.fans)
    assert Fan.GANG_SHANG_PAO not in result.fans


def test_self_draw_adds_one_fan_for_each_456_meld() -> None:
    hand = Hand.from_tiles([
        t(Suit.TIAO, 3), t(Suit.TIAO, 4), t(Suit.TIAO, 5),
        t(Suit.TIAO, 4), t(Suit.TIAO, 5), t(Suit.TIAO, 6),
        t(Suit.TONG, 8), t(Suit.TONG, 8), t(Suit.TONG, 8),
        t(Suit.TIAO, 7), t(Suit.TIAO, 7),
    ])
    self_draw = evaluate_hand(
        hand,
        EvaluationContext(win_method=WinMethod.SELF_DRAW, winning_tile=t(Suit.TIAO, 5)),
    )
    discard = evaluate_hand(
        hand,
        EvaluationContext(win_method=WinMethod.DISCARD, winning_tile=t(Suit.TIAO, 5)),
    )

    assert self_draw.fans.count(Fan.QIA_456) == 1
    assert self_draw.total_fan == 2
    assert Fan.QIA_456 in discard.fans


def test_zero_fan_point_discard_is_not_a_win() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TONG, 4), t(Suit.TONG, 5), t(Suit.TONG, 6),
        t(Suit.TIAO, 7), t(Suit.TIAO, 8), t(Suit.TIAO, 9),
        t(Suit.TIAO, 1), t(Suit.TIAO, 1),
    ])

    result = evaluate_hand(
        hand,
        EvaluationContext(win_method=WinMethod.DISCARD, winning_tile=t(Suit.TIAO, 1)),
    )

    assert not result.is_win
    assert result.fans == ()


@pytest.mark.parametrize(
    ("context", "expected"),
    [
        (EvaluationContext(win_method=WinMethod.DISCARD, gang_just_occurred=True), Fan.GANG_SHANG_PAO),
        (EvaluationContext(win_method=WinMethod.ROB_KONG), Fan.QIANG_GANG_HU),
        (EvaluationContext(last_wall_tile=True), Fan.HAI_DI_LAO_YUE),
        (EvaluationContext(reported_hu=True), Fan.BAO_HU),
    ],
)
def test_each_event_context_adds_its_matching_fan(context: EvaluationContext, expected: Fan) -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TONG, 7), t(Suit.TONG, 8), t(Suit.TONG, 9),
        t(Suit.TIAO, 1), t(Suit.TIAO, 2), t(Suit.TIAO, 3),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6),
    ])
    assert expected in evaluate_hand(hand, context).fans


def test_zero_fan_self_draw_is_not_a_win() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TONG, 7), t(Suit.TONG, 8), t(Suit.TONG, 9),
        t(Suit.TIAO, 1), t(Suit.TIAO, 2), t(Suit.TIAO, 3),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6),
    ])
    result = evaluate_hand(
        hand,
        EvaluationContext(win_method=WinMethod.SELF_DRAW, winning_tile=t(Suit.TIAO, 6)),
    )
    assert not result.is_win
    assert result.total_fan == 0
    assert result.fans == ()


def test_qinghu_discard_can_add_duanyaojiu() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6), t(Suit.TIAO, 7), t(Suit.TIAO, 7),
        t(Suit.TIAO, 9),
    ])

    result = evaluate_hand(
        hand,
        EvaluationContext(win_method=WinMethod.SELF_DRAW, qinghu_discard=t(Suit.TIAO, 9)),
    )

    assert result.is_win
    assert {Fan.LONG_QING, Fan.DUANYAOJIU} <= set(result.fans)
    assert result.total_fan == 4
