import pytest

from mahjong.analysis import analyze_discard, analyze_snapshot
from mahjong.hands import Hand, Meld, MeldType
from mahjong.snapshot import BoardSnapshot
from mahjong.tiles import Suit, Tile


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def two_sided_snapshot(*, visible_discards: tuple[Tile, ...] = ()) -> BoardSnapshot:
    return BoardSnapshot(
        Hand.from_tiles([
            t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
            t(Suit.TONG, 4), t(Suit.TONG, 5), t(Suit.TONG, 6),
            t(Suit.TIAO, 2), t(Suit.TIAO, 3),
            t(Suit.TIAO, 7), t(Suit.TIAO, 7),
            t(Suit.TONG, 9),
        ]),
        visible_discards=visible_discards,
    )


def test_analyze_discard_finds_two_sided_wait_and_counts_tiles() -> None:
    result = analyze_discard(two_sided_snapshot(), t(Suit.TONG, 9))

    assert result.is_tenpai
    assert result.effective_kind_count == 2
    assert result.total_remaining_count == 8
    assert [(draw.tile, draw.remaining_count) for draw in result.effective_draws] == [
        (t(Suit.TIAO, 1), 4),
        (t(Suit.TIAO, 4), 4),
    ]
    assert all(draw.evaluation.is_win for draw in result.effective_draws)


def test_visible_discards_reduce_effective_tile_counts() -> None:
    snapshot = two_sided_snapshot(
        visible_discards=(
            t(Suit.TIAO, 1), t(Suit.TIAO, 1), t(Suit.TIAO, 1), t(Suit.TIAO, 4),
        )
    )

    result = analyze_discard(snapshot, t(Suit.TONG, 9))

    assert [(draw.tile, draw.remaining_count) for draw in result.effective_draws] == [
        (t(Suit.TIAO, 1), 1),
        (t(Suit.TIAO, 4), 3),
    ]
    assert result.total_remaining_count == 4


def test_analyze_snapshot_returns_each_distinct_discard_and_prioritizes_tenpai() -> None:
    analyses = analyze_snapshot(two_sided_snapshot())

    assert len(analyses) == 10
    assert analyses[0].discarded_tile == t(Suit.TONG, 9)
    assert analyses[0].is_tenpai
    assert all(len({draw.tile for draw in result.effective_draws}) == result.effective_kind_count for result in analyses)


def test_analysis_supports_an_exposed_pung() -> None:
    pung = Meld(MeldType.PUNG, (t(Suit.TONG, 1),) * 3)
    snapshot = BoardSnapshot(
        Hand.from_tiles([
            t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
            t(Suit.TIAO, 2), t(Suit.TIAO, 3),
            t(Suit.TIAO, 7), t(Suit.TIAO, 7),
            t(Suit.TONG, 9),
        ], [pung])
    )

    result = analyze_discard(snapshot, t(Suit.TONG, 9))

    assert [(draw.tile, draw.remaining_count) for draw in result.effective_draws] == [
        (t(Suit.TIAO, 1), 4),
        (t(Suit.TIAO, 4), 4),
    ]


def test_analysis_rejects_a_hand_with_the_wrong_turn_size() -> None:
    snapshot = BoardSnapshot(
        Hand.from_tiles([
            t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
            t(Suit.TONG, 4), t(Suit.TONG, 5), t(Suit.TONG, 6),
            t(Suit.TONG, 7), t(Suit.TONG, 8), t(Suit.TONG, 9), t(Suit.TIAO, 1),
        ])
    )

    with pytest.raises(ValueError, match="post-draw concealed tile count 11"):
        analyze_snapshot(snapshot)
