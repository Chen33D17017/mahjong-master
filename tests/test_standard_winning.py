from mahjong.tiles import Suit, Tile
from mahjong.winning import find_standard_decompositions, is_standard_win


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_standard_win_with_chows_and_pungs() -> None:
    hand = [
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TONG, 4), t(Suit.TONG, 5), t(Suit.TONG, 6),
        t(Suit.TIAO, 7), t(Suit.TIAO, 8), t(Suit.TIAO, 9),
        t(Suit.TIAO, 1), t(Suit.TIAO, 1),
    ]
    assert is_standard_win(hand)


def test_standard_win_with_three_pungs() -> None:
    hand = [
        t(Suit.TONG, 1), t(Suit.TONG, 1), t(Suit.TONG, 1),
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TIAO, 9), t(Suit.TIAO, 9), t(Suit.TIAO, 9),
        t(Suit.TONG, 5), t(Suit.TONG, 5),
    ]
    assert is_standard_win(hand)


def test_non_winning_hand_is_rejected() -> None:
    hand = [
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 4),
        t(Suit.TONG, 5), t(Suit.TONG, 7), t(Suit.TONG, 8),
        t(Suit.TIAO, 1), t(Suit.TIAO, 3), t(Suit.TIAO, 5),
        t(Suit.TIAO, 7), t(Suit.TIAO, 9),
    ]
    assert not is_standard_win(hand)


def test_wrong_tile_count_is_not_a_win() -> None:
    hand = (
        [t(Suit.TONG, 1)] * 4
        + [t(Suit.TONG, 2)] * 3
        + [t(Suit.TONG, 3)] * 3
    )
    assert not is_standard_win(hand)
