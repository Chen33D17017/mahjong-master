import pytest

from mahjong.hands import Hand, Meld, MeldType
from mahjong.snapshot import BoardSnapshot, SnapshotEvent, evaluate_snapshot
from mahjong.tiles import Suit, Tile, tile_from_id


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def test_snapshot_evaluates_hand_with_an_exposed_pung() -> None:
    pung = Meld(MeldType.PUNG, (t(Suit.TONG, 1),) * 3)
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 3), t(Suit.TONG, 4),
        t(Suit.TONG, 5), t(Suit.TONG, 6), t(Suit.TONG, 7),
        t(Suit.TIAO, 9), t(Suit.TIAO, 9),
    ], [pung])

    result = evaluate_snapshot(BoardSnapshot(hand))

    assert not result.is_win


def test_snapshot_evaluates_hand_with_an_exposed_kong() -> None:
    kong = Meld(MeldType.KONG, (t(Suit.TONG, 1),) * 4)
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 3), t(Suit.TONG, 4),
        t(Suit.TONG, 5), t(Suit.TONG, 6), t(Suit.TONG, 7),
        t(Suit.TIAO, 9), t(Suit.TIAO, 9),
    ], [kong])

    result = evaluate_snapshot(BoardSnapshot(hand))

    assert result.is_win
    assert result.decomposition is not None
    assert result.decomposition.exposed_melds == (kong,)


def test_snapshot_counts_current_hand_other_melds_and_discards() -> None:
    own_pung = Meld(MeldType.PUNG, (t(Suit.TONG, 1),) * 3)
    other_pung = Meld(MeldType.PUNG, (t(Suit.TIAO, 9),) * 3)
    hand = Hand.from_tiles([
        t(Suit.TONG, 2), t(Suit.TONG, 3), t(Suit.TONG, 4),
        t(Suit.TONG, 5), t(Suit.TONG, 6), t(Suit.TONG, 7),
        t(Suit.TIAO, 8), t(Suit.TIAO, 8),
    ], [own_pung])
    snapshot = BoardSnapshot(
        hand,
        visible_discards=(t(Suit.TIAO, 1),),
        visible_melds=(other_pung,),
    )

    assert len(snapshot.visible_tiles) == 15
    assert snapshot.remaining_tile_counts[t(Suit.TONG, 1).tile_id] == 1
    assert snapshot.remaining_tile_counts[t(Suit.TIAO, 9).tile_id] == 1
    assert snapshot.remaining_tile_counts[t(Suit.TIAO, 1).tile_id] == 3


def test_snapshot_accepts_a_valid_remaining_wall_count() -> None:
    hand = Hand.from_tiles([t(Suit.TONG, 1)] * 2)

    snapshot = BoardSnapshot(hand, wall_remaining_count=30)

    assert snapshot.wall_remaining_count == 30


def test_snapshot_rejects_wall_count_larger_than_unknown_tiles() -> None:
    hand = Hand.from_tiles([t(Suit.TONG, 1)] * 2)

    with pytest.raises(ValueError, match="cannot exceed unknown tiles"):
        BoardSnapshot(hand, wall_remaining_count=71)


def test_snapshot_translates_last_event_to_evaluation_context() -> None:
    hand = Hand.from_tiles([
        t(Suit.TIAO, 3), t(Suit.TIAO, 4), t(Suit.TIAO, 5),
        t(Suit.TIAO, 4), t(Suit.TIAO, 5), t(Suit.TIAO, 6),
        t(Suit.TONG, 8), t(Suit.TONG, 8), t(Suit.TONG, 8),
        t(Suit.TIAO, 7), t(Suit.TIAO, 7),
    ])
    snapshot = BoardSnapshot(
        hand,
        last_event=SnapshotEvent.SELF_DRAW,
        winning_tile=t(Suit.TIAO, 5),
    )

    result = evaluate_snapshot(snapshot)

    assert result.total_fan == 2


def test_snapshot_rejects_duplicate_active_players_and_too_many_visible_tiles() -> None:
    hand = Hand.from_tiles([])
    with pytest.raises(ValueError):
        BoardSnapshot(hand, active_players=(0, 0))

    hand_with_four = Hand.from_tiles([tile_from_id(0)] * 4)
    with pytest.raises(ValueError):
        BoardSnapshot(hand_with_four, visible_discards=(tile_from_id(0),))
