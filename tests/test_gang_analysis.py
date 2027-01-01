from mahjong.gang_analysis import analyze_gang_snapshot, find_gang_candidates
from mahjong.hands import Hand, Meld, MeldType
from mahjong.snapshot import BoardSnapshot
from mahjong.tiles import Suit, Tile


def t(suit: Suit, rank: int) -> Tile:
    return Tile(suit, rank)


def concealed_kong_snapshot() -> BoardSnapshot:
    return BoardSnapshot(Hand.from_tiles([
        *(t(Suit.TONG, 8) for _ in range(4)),
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TIAO, 2), t(Suit.TIAO, 3), t(Suit.TIAO, 7), t(Suit.TIAO, 7),
    ]))


def added_kong_snapshot() -> BoardSnapshot:
    return BoardSnapshot(Hand.from_tiles([
        t(Suit.TONG, 8),
        t(Suit.TONG, 1), t(Suit.TONG, 2), t(Suit.TONG, 3),
        t(Suit.TIAO, 2), t(Suit.TIAO, 3), t(Suit.TIAO, 7), t(Suit.TIAO, 7),
    ], [Meld(MeldType.PUNG, (t(Suit.TONG, 8),) * 3)]))


def test_finds_concealed_kong() -> None:
    candidates = find_gang_candidates(concealed_kong_snapshot())

    assert candidates == (candidates[0],)
    assert candidates[0].tile == t(Suit.TONG, 8)
    assert candidates[0].kind == "concealed"


def test_concealed_kong_replacement_can_be_gang_shang_hua() -> None:
    result = analyze_gang_snapshot(concealed_kong_snapshot())[0]

    winning = {item.tile for item in result.winning_replacements}
    assert winning == {t(Suit.TIAO, 1), t(Suit.TIAO, 4)}
    assert all(item.evaluation.total_fan >= 2 for item in result.winning_replacements)
    assert all(
        any(fan.value == "gang_shang_hua" for fan in item.evaluation.fans)
        for item in result.winning_replacements
    )


def test_added_kong_replacement_uses_the_same_flow() -> None:
    candidates = find_gang_candidates(added_kong_snapshot())
    assert candidates == (candidates[0],)
    assert candidates[0].kind == "added"

    result = analyze_gang_snapshot(added_kong_snapshot())[0]
    assert {item.tile for item in result.winning_replacements} == {
        t(Suit.TIAO, 1), t(Suit.TIAO, 4)
    }


def test_gang_analysis_requires_post_draw_structure() -> None:
    snapshot = BoardSnapshot(Hand.from_tiles([t(Suit.TONG, 8)] * 4))

    try:
        analyze_gang_snapshot(snapshot)
    except ValueError as error:
        assert "M2-B requires" in str(error)
    else:
        raise AssertionError("invalid turn size should be rejected")
