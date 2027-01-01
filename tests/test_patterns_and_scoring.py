import pytest

from mahjong.hands import Hand
from mahjong.patterns import Fan, evaluate_qinghu_fans, evaluate_standard_fans
from mahjong.scoring import discard_score, self_draw_score
from mahjong.tiles import Suit, Tile


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_static_fans_are_accumulated() -> None:
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 5), t(Suit.TONG, 5), t(Suit.TONG, 5),
        t(Suit.TIAO, 8), t(Suit.TIAO, 8), t(Suit.TIAO, 8),
        t(Suit.TONG, 8), t(Suit.TONG, 8),
    ])
    result = evaluate_standard_fans(hand)
    assert Fan.DUI_DUI_HU in result.fans
    assert Fan.JIANG_DUI in result.fans
    assert result.total_fan == 4


def test_qinghu_and_long_qing_have_confirmed_values() -> None:
    ordinary = [
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 4), t(Suit.TONG, 4),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6), t(Suit.TIAO, 7), t(Suit.TIAO, 7),
        t(Suit.TIAO, 9), t(Suit.TIAO, 9), t(Suit.TONG, 1),
    ]
    assert evaluate_qinghu_fans(ordinary).total_fan == 2

    long = [
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4), t(Suit.TIAO, 6), t(Suit.TIAO, 6),
        t(Suit.TIAO, 7), t(Suit.TIAO, 7), t(Suit.TIAO, 9),
    ]
    assert evaluate_qinghu_fans(long).fans == (Fan.LONG_QING,)
    assert evaluate_qinghu_fans(long).total_fan == 3


def test_score_table_and_no_cap_extension() -> None:
    assert discard_score(0) == 1
    assert discard_score(4) == 16
    assert discard_score(5) == 32
    assert self_draw_score(1) == 4
    assert self_draw_score(4) == 18
    with pytest.raises(ValueError):
        self_draw_score(0)
