"""Pure settlement functions for wins, gangs, and check-call payments."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Mapping

from .scoring import discard_score, self_draw_score


class WinMethod(str, Enum):
    SELF_DRAW = "self_draw"
    DISCARD = "discard"
    ROB_KONG = "rob_kong"


@dataclass(frozen=True, slots=True)
class Payment:
    payer: int
    receiver: int
    points: int
    reason: str


def settle_win(
    winner: int,
    fan_count: int,
    method: WinMethod,
    active_players: Iterable[int],
    discarder: int | None = None,
    qinghu_failure_extra_fan: bool = False,
) -> tuple[Payment, ...]:
    """Create the win payments without mutating game state."""

    if method in (WinMethod.DISCARD, WinMethod.ROB_KONG) and discarder is None:
        raise ValueError("discarder is required for a discard or rob-kong win")
    effective_fan = fan_count + (2 if qinghu_failure_extra_fan else 0)
    if effective_fan < 0:
        raise ValueError("fan count cannot be negative")
    active = tuple(active_players)

    if method in (WinMethod.DISCARD, WinMethod.ROB_KONG):
        assert discarder is not None
        if discarder == winner:
            raise ValueError("winner cannot be the discarder")
        return (Payment(discarder, winner, discard_score(effective_fan), method.value),)

    if effective_fan == 0:
        raise ValueError("0-fan self-draw is not allowed")
    points = self_draw_score(effective_fan)
    return tuple(
        Payment(player, winner, points, method.value)
        for player in active
        if player != winner
    )


def settle_gang(owner: int, active_players: Iterable[int], points: int = 2) -> tuple[Payment, ...]:
    """Charge every player active when the gang occurs."""

    if points < 0:
        raise ValueError("gang points cannot be negative")
    return tuple(
        Payment(player, owner, points, "gang")
        for player in active_players
        if player != owner
    )


def settle_check_call(
    highest_fan_by_player: Mapping[int, int | None],
) -> tuple[Payment, ...]:
    """At a draw, non-listening players pay every listening player.

    A value of ``None`` means the player is not listening. Each listening
    player's highest possible fan count determines that payment.
    """

    listeners = {
        player: fan
        for player, fan in highest_fan_by_player.items()
        if fan is not None
    }
    non_listeners = [player for player, fan in highest_fan_by_player.items() if fan is None]
    return tuple(
        Payment(payer, listener, discard_score(fan), "check_call")
        for payer in non_listeners
        for listener, fan in listeners.items()
    )
