"""Stateless one-discard牌效分析。"""

from __future__ import annotations

from dataclasses import dataclass, replace

from .evaluator import EvaluationContext, HandEvaluation, evaluate_hand
from .hands import Hand
from .settlement import WinMethod
from .snapshot import BoardSnapshot
from .tiles import TILE_KIND_COUNT, Tile, tile_from_id


@dataclass(frozen=True, slots=True)
class EffectiveDraw:
    """One tile kind that completes the hand after a discard."""

    tile: Tile
    remaining_count: int
    evaluation: HandEvaluation


@dataclass(frozen=True, slots=True)
class DiscardAnalysis:
    """牌效結果 for one discard candidate."""

    discarded_tile: Tile
    effective_draws: tuple[EffectiveDraw, ...]

    @property
    def is_tenpai(self) -> bool:
        return bool(self.effective_draws)

    @property
    def effective_kind_count(self) -> int:
        return len(self.effective_draws)

    @property
    def total_remaining_count(self) -> int:
        return sum(draw.remaining_count for draw in self.effective_draws)


def analyze_snapshot(
    snapshot: BoardSnapshot,
    *,
    draw_context: EvaluationContext | None = None,
) -> tuple[DiscardAnalysis, ...]:
    """Analyze every distinct concealed tile that can be discarded.

    M2-A models a one-step decision: discard one tile, then draw one tile and
    evaluate the resulting hand.  The current hand must contain the structural
    number of tiles for its exposed meld count (11 concealed tiles with no
    melds, 8 with one meld, and so on).

    The default draw context is self-draw because an effective draw represents
    a tile drawn after the discard.  Callers may provide another context when
    they need to model a special event explicitly.
    """

    _validate_analysis_hand(snapshot.hand)
    context = draw_context or EvaluationContext(win_method=WinMethod.SELF_DRAW)
    analyses = [
        analyze_discard(snapshot, tile_from_id(tile_id), draw_context=context)
        for tile_id, count in enumerate(snapshot.hand.concealed)
        if count
    ]
    return tuple(
        sorted(
            analyses,
            key=lambda item: (
                not item.is_tenpai,
                -item.total_remaining_count,
                -item.effective_kind_count,
                item.discarded_tile.tile_id,
            ),
        )
    )


def analyze_discard(
    snapshot: BoardSnapshot,
    discarded_tile: Tile,
    *,
    draw_context: EvaluationContext | None = None,
) -> DiscardAnalysis:
    """Analyze one discard without mutating the supplied snapshot."""

    _validate_analysis_hand(snapshot.hand)
    if snapshot.hand.concealed[discarded_tile.tile_id] == 0:
        raise ValueError(f"discarded tile is not in the concealed hand: {discarded_tile}")

    after_discard = _remove_one(snapshot.hand, discarded_tile)
    context = draw_context or EvaluationContext(win_method=WinMethod.SELF_DRAW)
    effective_draws: list[EffectiveDraw] = []

    for tile_id, remaining_count in enumerate(snapshot.remaining_tile_counts):
        if remaining_count <= 0:
            continue
        drawn_tile = tile_from_id(tile_id)
        after_draw = _add_one(after_discard, drawn_tile)
        evaluation = evaluate_hand(after_draw, replace(context, winning_tile=drawn_tile))
        if evaluation.is_win:
            effective_draws.append(
                EffectiveDraw(drawn_tile, remaining_count, evaluation)
            )

    return DiscardAnalysis(discarded_tile, tuple(effective_draws))

def _validate_analysis_hand(hand: Hand) -> None:
    expected = 11 - 3 * len(hand.melds)
    if hand.concealed_tile_count != expected:
        raise ValueError(
            "M2-A requires the post-draw concealed tile count "
            f"{expected} for {len(hand.melds)} exposed meld(s); "
            f"got {hand.concealed_tile_count}"
        )


def _remove_one(hand: Hand, tile: Tile) -> Hand:
    counts = list(hand.concealed)
    counts[tile.tile_id] -= 1
    return _hand_from_counts(counts, hand)


def _add_one(hand: Hand, tile: Tile) -> Hand:
    counts = list(hand.concealed)
    counts[tile.tile_id] += 1
    return _hand_from_counts(counts, hand)


def _hand_from_counts(counts: list[int], source: Hand) -> Hand:
    tiles = [
        tile_from_id(tile_id)
        for tile_id in range(TILE_KIND_COUNT)
        for _ in range(counts[tile_id])
    ]
    return Hand.from_tiles(tiles, source.melds)
