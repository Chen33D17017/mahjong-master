"""Single-hand win and fan evaluation.

This module is the public entry point for evaluating a completed hand.  Static
fan patterns come from the tiles; event fans are enabled only when the caller
provides the corresponding game-event context.
"""

from dataclasses import dataclass
from enum import Enum

from .hands import Hand
from .patterns import Fan, FanResult, evaluate_qinghu_fans, evaluate_standard_fans
from .settlement import WinMethod
from .tiles import Suit, Tile
from .winning import StandardDecomposition, find_standard_decompositions, is_long_qinghu, is_qinghu


class WinningType(str, Enum):
    NONE = "none"
    STANDARD = "standard"
    QINGHU = "qinghu"
    LONG_QING = "long_qing"


@dataclass(frozen=True, slots=True)
class EvaluationContext:
    """Optional event facts needed for non-static fan patterns."""

    win_method: WinMethod | None = None
    winning_tile: Tile | None = None
    qinghu_discard: Tile | None = None
    gang_just_occurred: bool = False
    last_wall_tile: bool = False
    reported_hu: bool = False


@dataclass(frozen=True, slots=True)
class HandEvaluation:
    """Explainable result of evaluating one hand."""

    is_win: bool
    winning_type: WinningType
    fan_result: FanResult | None
    decomposition: StandardDecomposition | None = None

    @property
    def total_fan(self) -> int:
        return 0 if self.fan_result is None else self.fan_result.total_fan

    @property
    def fans(self) -> tuple[Fan, ...]:
        return () if self.fan_result is None else self.fan_result.fans


def evaluate_hand(hand: Hand, context: EvaluationContext | None = None) -> HandEvaluation:
    """Determine whether ``hand`` wins and calculate all applicable fans.

    Qinghu is checked before ordinary decompositions because it is a distinct
    special hand in the confirmed rules.  For an ordinary hand, the highest
    scoring valid decomposition is selected when multiple decompositions exist.
    """

    context = context or EvaluationContext()

    if is_qinghu(hand):
        if context.win_method is not WinMethod.SELF_DRAW:
            return HandEvaluation(False, WinningType.NONE, None)
        winning_type = WinningType.LONG_QING if is_long_qinghu(hand) else WinningType.QINGHU
        fan_result = evaluate_qinghu_fans(hand, context.qinghu_discard)
        if _is_one_suit(hand):
            fan_result = _append_fans(fan_result, Fan.QING_YI_SE)
        return HandEvaluation(True, winning_type, _append_event_fans(fan_result, context))

    decompositions = find_standard_decompositions(hand)
    if not decompositions:
        return HandEvaluation(False, WinningType.NONE, None)

    candidates = tuple(
        (evaluate_standard_fans(hand, decomposition), decomposition)
        for decomposition in decompositions
    )
    fan_result, decomposition = max(candidates, key=lambda item: item[0].total_fan)
    if context.winning_tile is not None and context.winning_tile.rank == 5:
        qia_count = _count_456_melds(decomposition)
        fan_result = _append_fans(fan_result, *(Fan.QIA_456 for _ in range(qia_count)))
    fan_result = _append_event_fans(fan_result, context)
    if fan_result.total_fan == 0:
        return HandEvaluation(False, WinningType.NONE, None)
    return HandEvaluation(
        True,
        WinningType.STANDARD,
        fan_result,
        decomposition,
    )


def _append_event_fans(result: FanResult, context: EvaluationContext) -> FanResult:
    extra: list[Fan] = []
    if context.reported_hu:
        extra.append(Fan.BAO_HU)
    if context.last_wall_tile:
        extra.append(Fan.HAI_DI_LAO_YUE)
    if context.gang_just_occurred:
        if context.win_method is WinMethod.SELF_DRAW:
            extra.append(Fan.GANG_SHANG_HUA)
        elif context.win_method is WinMethod.DISCARD:
            extra.append(Fan.GANG_SHANG_PAO)
    if context.win_method is WinMethod.ROB_KONG:
        extra.append(Fan.QIANG_GANG_HU)
    return FanResult(result.fans + tuple(extra))


def _append_fans(result: FanResult, *fans: Fan) -> FanResult:
    return FanResult(result.fans + tuple(fans))


def _count_456_melds(decomposition: StandardDecomposition) -> int:
    concealed_count = sum(
        tuple(tile.rank for tile in meld.tiles) == (4, 5, 6)
        for meld in decomposition.melds
    )
    exposed_count = sum(
        tuple(sorted(tile.rank for tile in meld.tiles)) == (4, 5, 6)
        for meld in decomposition.exposed_melds
    )
    return concealed_count + exposed_count


def _is_one_suit(hand: Hand) -> bool:
    suits = {tile.suit for meld in hand.melds for tile in meld.tiles}
    for tile_id, count in enumerate(hand.concealed):
        if count:
            suits.add(Suit.TONG if tile_id < 9 else Suit.TIAO)
    return len(suits) == 1
