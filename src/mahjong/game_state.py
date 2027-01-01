"""Minimal, immutable game-state objects used by the M1 rules engine."""

from dataclasses import dataclass

from .hands import Hand
from .tiles import Tile


@dataclass(frozen=True, slots=True)
class PlayerState:
    hand: Hand
    discards: tuple[Tile, ...] = ()
    has_won: bool = False
    reported_hu: bool = False
    qinghu_declared: bool = False


@dataclass(frozen=True, slots=True)
class GameState:
    """State snapshot; action validation and transitions will follow in M1-D/E."""

    players: tuple[PlayerState, ...]
    remaining_wall: tuple[Tile, ...]
    dealer: int
    current_player: int
    last_discard: Tile | None = None

    def __post_init__(self) -> None:
        if len(self.players) != 4:
            raise ValueError("the M1 game state supports exactly four players")
        if not 0 <= self.dealer < 4 or not 0 <= self.current_player < 4:
            raise ValueError("dealer and current_player must be player indexes")

    @property
    def active_player_indexes(self) -> tuple[int, ...]:
        return tuple(index for index, player in enumerate(self.players) if not player.has_won)
