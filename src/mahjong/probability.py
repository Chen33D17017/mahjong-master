"""Exact one-draw probabilities for M3-A."""

from __future__ import annotations

from dataclasses import dataclass

from .analysis import DiscardAnalysis, analyze_snapshot
from .gang_analysis import GangAnalysis, analyze_gang_snapshot
from .snapshot import BoardSnapshot


@dataclass(frozen=True, slots=True)
class DiscardProbability:
    analysis: DiscardAnalysis
    effective_probability: float
    expected_fan_per_draw: float
    conditional_average_fan: float | None


@dataclass(frozen=True, slots=True)
class GangProbability:
    analysis: GangAnalysis
    win_probability: float
    expected_fan_per_draw: float
    conditional_average_fan: float | None


@dataclass(frozen=True, slots=True)
class ProbabilityResult:
    wall_remaining_count: int
    discard_options: tuple[DiscardProbability, ...]
    gang_options: tuple[GangProbability, ...]


def analyze_probability(snapshot: BoardSnapshot) -> ProbabilityResult:
    """Calculate exact next-draw probabilities from the supplied wall size.

    This is intentionally one draw only.  It does not model opponent hands,
    future discard choices, or the order of the remaining wall.
    """

    wall = snapshot.wall_remaining_count
    if wall is None:
        raise ValueError("M3-A requires wall_remaining_count")

    discard_options = tuple(
        sorted(
            (_discard_probability(item, wall) for item in analyze_snapshot(snapshot)),
            key=lambda item: (-item.effective_probability, -item.expected_fan_per_draw, item.analysis.discarded_tile.tile_id),
        )
    )
    gang_options = tuple(
        sorted(
            (_gang_probability(item, wall) for item in analyze_gang_snapshot(snapshot)),
            key=lambda item: (-item.win_probability, -item.expected_fan_per_draw, item.analysis.candidate.tile.tile_id),
        )
    )
    return ProbabilityResult(wall, discard_options, gang_options)


def _discard_probability(analysis: DiscardAnalysis, wall: int) -> DiscardProbability:
    effective_count = analysis.total_remaining_count
    weighted_fan = sum(
        draw.remaining_count * draw.evaluation.total_fan
        for draw in analysis.effective_draws
    )
    expected_fan = weighted_fan / wall
    conditional_average = weighted_fan / effective_count if effective_count else None
    return DiscardProbability(
        analysis,
        effective_count / wall,
        expected_fan,
        conditional_average,
    )


def _gang_probability(analysis: GangAnalysis, wall: int) -> GangProbability:
    winning = analysis.winning_replacements
    winning_count = sum(item.remaining_count for item in winning)
    weighted_fan = sum(
        item.remaining_count * item.evaluation.total_fan
        for item in winning
    )
    expected_fan = weighted_fan / wall
    conditional_average = weighted_fan / winning_count if winning_count else None
    return GangProbability(
        analysis,
        winning_count / wall,
        expected_fan,
        conditional_average,
    )
