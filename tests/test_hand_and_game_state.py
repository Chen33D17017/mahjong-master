import pytest

from mahjong.game_state import GameState, PlayerState
from mahjong.hands import Hand, Meld, MeldType
from mahjong.tiles import Suit, Tile


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_meld_validation_and_hand_with_exposed_pung() -> None:
    pung = Meld(MeldType.PUNG, (t(Suit.TONG, 1),) * 3)
    hand = Hand.from_tiles(
        [
            t(Suit.TONG, 2), t(Suit.TONG, 3), t(Suit.TONG, 4),
            t(Suit.TONG, 5), t(Suit.TONG, 6), t(Suit.TONG, 7),
            t(Suit.TIAO, 9), t(Suit.TIAO, 9),
        ],
        [pung],
    )
    assert hand.exposed_meld_count == 1
    assert hand.structural_tile_count == 11


def test_invalid_meld_is_rejected() -> None:
    with pytest.raises(ValueError):
        Meld(MeldType.CHOW, (t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TIAO, 3)))


def test_game_state_requires_four_players() -> None:
    empty_hand = Hand.from_tiles([])
    players = (PlayerState(empty_hand),) * 3
    with pytest.raises(ValueError):
        GameState(players, (), dealer=0, current_player=0)
