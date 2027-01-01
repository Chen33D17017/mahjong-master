from mahjong.hands import Hand, Meld, MeldType
from mahjong.tiles import Suit, Tile
from mahjong.winning import is_clean_qinghu, is_long_qinghu, is_qinghu, qinghu_discards


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_qinghu_five_pairs_and_discard() -> None:
    hand = [
        t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6),
        t(Suit.TIAO, 7), t(Suit.TIAO, 7),
        t(Suit.TIAO, 9), t(Suit.TIAO, 9),
        t(Suit.TONG, 1),
    ]
    assert is_qinghu(hand)
    assert qinghu_discards(hand) == (t(Suit.TONG, 1),)


def test_long_qinghu_allows_four_of_a_kind_as_two_pairs() -> None:
    hand = [
        t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4),
        t(Suit.TIAO, 6), t(Suit.TIAO, 6),
        t(Suit.TIAO, 7), t(Suit.TIAO, 7),
        t(Suit.TIAO, 9),
    ]
    assert is_long_qinghu(hand)


def test_clean_qinghu_requires_one_suit() -> None:
    hand = [
        t(Suit.TONG, 1), t(Suit.TONG, 1),
        t(Suit.TONG, 2), t(Suit.TONG, 2),
        t(Suit.TONG, 4), t(Suit.TONG, 4),
        t(Suit.TONG, 6), t(Suit.TONG, 6),
        t(Suit.TONG, 8), t(Suit.TONG, 8),
        t(Suit.TONG, 9),
    ]
    assert is_clean_qinghu(hand)


def test_qinghu_is_not_allowed_with_exposed_meld() -> None:
    pung = Meld(MeldType.PUNG, (t(Suit.TONG, 1),) * 3)
    hand = Hand.from_tiles(
        [t(Suit.TONG, 2), t(Suit.TONG, 2), t(Suit.TONG, 3), t(Suit.TONG, 3)],
        [pung],
    )
    assert not is_qinghu(hand)
