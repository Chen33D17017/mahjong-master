"""Stateless analysis of gang choices and the replacement draw."""

from __future__ import annotations

from dataclasses import dataclass

from .analysis import DiscardAnalysis, analyze_snapshot
from .evaluator import EvaluationContext, HandEvaluation, evaluate_hand
from .hands import Hand, Meld, MeldType
from .settlement import WinMethod
from .snapshot import BoardSnapshot
from .tiles import TILE_KIND_COUNT, Tile, tile_from_id


@dataclass(frozen=True, slots=True)
class GangCandidate:
    """A legal concealed or added-kong action from the supplied snapshot."""

    tile: Tile
    kind: str  # ``concealed`` or ``added``


@dataclass(frozen=True, slots=True)
class GangReplacement:
    """One possible replacement tile after a gang."""

    tile: Tile
    remaining_count: int
    evaluation: HandEvaluation
    next_discards: tuple[DiscardAnalysis, ...] = ()


@dataclass(frozen=True, slots=True)
class GangAnalysis:
    candidate: GangCandidate
    replacements: tuple[GangReplacement, ...]

    @property
    def winning_replacements(self) -> tuple[GangReplacement, ...]:
        return tuple(item for item in self.replacements if item.evaluation.is_win)

    @property
    def total_remaining_count(self) -> int:
        return sum(item.remaining_count for item in self.replacements)


def find_gang_candidates(snapshot: BoardSnapshot) -> tuple[GangCandidate, ...]:
    """List concealed and added kongs available from the current hand.

    A direct exposed kong called from another player's discard needs that
    incoming discard as an explicit action input, so it is intentionally not
    inferred from a static snapshot.
    """

    candidates: list[GangCandidate] = []
    for tile_id, count in enumerate(snapshot.hand.concealed):
        if count == 4:
            candidates.append(GangCandidate(tile_from_id(tile_id), "concealed"))

    for meld in snapshot.hand.melds:
        if meld.kind is MeldType.PUNG and snapshot.hand.concealed[meld.tiles[0].tile_id] >= 1:
            candidates.append(GangCandidate(meld.tiles[0], "added"))
    return tuple(candidates)


def analyze_gang_snapshot(snapshot: BoardSnapshot) -> tuple[GangAnalysis, ...]:
    """Analyze every available gang and its immediate replacement draws."""

    _validate_gang_hand(snapshot.hand)
    analyses: list[GangAnalysis] = []
    for candidate in find_gang_candidates(snapshot):
        after_gang = _apply_gang(snapshot.hand, candidate)
        replacements: list[GangReplacement] = []
        for tile_id, remaining_count in enumerate(snapshot.remaining_tile_counts):
            if remaining_count <= 0:
                continue
            replacement_tile = tile_from_id(tile_id)
            after_replacement = _add_one(after_gang, replacement_tile)
            evaluation = evaluate_hand(
                after_replacement,
                EvaluationContext(
                    win_method=WinMethod.SELF_DRAW,
                    winning_tile=replacement_tile,
                    gang_just_occurred=True,
                ),
            )
            next_discards = ()
            if not evaluation.is_win:
                next_snapshot = BoardSnapshot(
                    hand=after_replacement,
                    visible_discards=snapshot.visible_discards,
                    visible_melds=snapshot.visible_melds,
                    active_players=snapshot.active_players,
                    player_index=snapshot.player_index,
                )
                next_discards = analyze_snapshot(next_snapshot)[:3]
            replacements.append(
                GangReplacement(
                    replacement_tile,
                    remaining_count,
                    evaluation,
                    next_discards,
                )
            )
        analyses.append(GangAnalysis(candidate, tuple(replacements)))
    return tuple(
        sorted(
            analyses,
            key=lambda item: (
                -len(item.winning_replacements),
                -item.total_remaining_count,
                item.candidate.tile.tile_id,
            ),
        )
    )


def _validate_gang_hand(hand: Hand) -> None:
    expected = 11 - 3 * len(hand.melds)
    if hand.concealed_tile_count != expected:
        raise ValueError(
            "M2-B requires the post-draw concealed tile count "
            f"{expected} for {len(hand.melds)} exposed meld(s); "
            f"got {hand.concealed_tile_count}"
        )


def _apply_gang(hand: Hand, candidate: GangCandidate) -> Hand:
    counts = list(hand.concealed)
    melds = list(hand.melds)
    if candidate.kind == "concealed":
        for _ in range(4):
            counts[candidate.tile.tile_id] -= 1
        melds.append(Meld(MeldType.KONG, (candidate.tile,) * 4))
    elif candidate.kind == "added":
        counts[candidate.tile.tile_id] -= 1
        for index, meld in enumerate(melds):
            if meld.kind is MeldType.PUNG and meld.tiles[0] == candidate.tile:
                melds[index] = Meld(MeldType.KONG, (candidate.tile,) * 4)
                break
        else:
            raise ValueError(f"no pung available to add-kong: {candidate.tile}")
    else:
        raise ValueError(f"unsupported gang kind: {candidate.kind}")
    return _hand_from_counts(counts, tuple(melds))


def _add_one(hand: Hand, tile: Tile) -> Hand:
    counts = list(hand.concealed)
    counts[tile.tile_id] += 1
    return _hand_from_counts(counts, hand.melds)


def _hand_from_counts(counts: list[int], melds: tuple[Meld, ...]) -> Hand:
    tiles = [
        tile_from_id(tile_id)
        for tile_id in range(TILE_KIND_COUNT)
        for _ in range(counts[tile_id])
    ]
    return Hand.from_tiles(tiles, melds)
