"""Stateless, explainable M2-C action recommendations."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from .analysis import DiscardAnalysis, EffectiveDraw, analyze_snapshot
from .gang_analysis import GangAnalysis, GangReplacement, analyze_gang_snapshot
from .patterns import FAN_NAMES
from .snapshot import BoardSnapshot


@dataclass(frozen=True, slots=True)
class DiscardRecommendation:
    """A ranked discard option with the metrics shown to the user."""

    analysis: DiscardAnalysis
    winning_remaining_count: int
    max_fan: int
    max_fan_names: tuple[str, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class GangRecommendation:
    """A ranked gang option, kept separate from discard choices."""

    analysis: GangAnalysis
    winning_remaining_count: int
    max_fan: int
    max_fan_names: tuple[str, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class RecommendationResult:
    discard_options: tuple[DiscardRecommendation, ...]
    gang_options: tuple[GangRecommendation, ...]

    @property
    def best_discard(self) -> DiscardRecommendation | None:
        return self.discard_options[0] if self.discard_options else None

    @property
    def best_gang(self) -> GangRecommendation | None:
        return self.gang_options[0] if self.gang_options else None


def recommend_snapshot(snapshot: BoardSnapshot) -> RecommendationResult:
    """Rank discard and gang choices without storing game state or simulating turns."""

    discard_options = tuple(
        sorted(
            (_build_discard_recommendation(item) for item in analyze_snapshot(snapshot)),
            key=_discard_sort_key,
        )
    )
    gang_options = tuple(
        sorted(
            (_build_gang_recommendation(item) for item in analyze_gang_snapshot(snapshot)),
            key=_gang_sort_key,
        )
    )
    return RecommendationResult(discard_options, gang_options)


def _build_discard_recommendation(analysis: DiscardAnalysis) -> DiscardRecommendation:
    max_fan = max((draw.evaluation.total_fan for draw in analysis.effective_draws), default=0)
    max_fan_draws = tuple(
        draw for draw in analysis.effective_draws if draw.evaluation.total_fan == max_fan
    )
    max_fan_names = _fan_names(max_fan_draws)
    if not analysis.is_tenpai:
        reason = "目前沒有直接胡牌進張"
    else:
        reason = f"有效牌最多 {analysis.total_remaining_count} 張"
        if max_fan:
            reason += f"，最高 {max_fan} 番"
    return DiscardRecommendation(
        analysis,
        sum(draw.remaining_count for draw in analysis.effective_draws),
        max_fan,
        max_fan_names,
        reason,
    )


def _build_gang_recommendation(analysis: GangAnalysis) -> GangRecommendation:
    winning = analysis.winning_replacements
    max_fan = max((item.evaluation.total_fan for item in winning), default=0)
    max_fan_names = _fan_names(item for item in winning if item.evaluation.total_fan == max_fan)
    winning_remaining_count = sum(item.remaining_count for item in winning)
    if winning:
        reason = f"有 {winning_remaining_count} 張補牌可以直接杠上花"
        if max_fan:
            reason += f"，最高 {max_fan} 番"
    else:
        reason = "補牌後沒有直接胡牌"
    return GangRecommendation(analysis, winning_remaining_count, max_fan, max_fan_names, reason)


def _discard_sort_key(item: DiscardRecommendation) -> tuple[int, int, int, int, int]:
    analysis = item.analysis
    return (
        not analysis.is_tenpai,
        -analysis.total_remaining_count,
        -item.max_fan,
        -analysis.effective_kind_count,
        analysis.discarded_tile.tile_id,
    )


def _gang_sort_key(item: GangRecommendation) -> tuple[int, int, int, int, int]:
    analysis = item.analysis
    return (
        -item.winning_remaining_count,
        -item.max_fan,
        -len(analysis.winning_replacements),
        -analysis.total_remaining_count,
        analysis.candidate.tile.tile_id,
    )


def _fan_names(draws: Iterable[EffectiveDraw | GangReplacement]) -> tuple[str, ...]:
    names: set[str] = set()
    for draw in draws:
        for fan in draw.evaluation.fans:
            names.add(FAN_NAMES[fan])
    return tuple(sorted(names))
