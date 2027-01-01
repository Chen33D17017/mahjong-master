"""Immutable, stateless input snapshots for board-level analysis."""

from dataclasses import dataclass
from enum import Enum

from .evaluator import EvaluationContext, HandEvaluation, evaluate_hand
from .hands import Hand, Meld
from .settlement import WinMethod
from .tiles import COPIES_PER_TILE, Tile, counts_from_tiles, tile_from_id


class SnapshotEvent(str, Enum):
    """The last win-relevant event known to the caller."""

    NONE = "none"
    SELF_DRAW = "self_draw"
    DISCARD = "discard"
    ROB_KONG = "rob_kong"


@dataclass(frozen=True, slots=True)
class BoardSnapshot:
    """Everything needed to analyze the currently visible board.

    ``hand.melds`` contains the current player's exposed melds.  The separate
    ``visible_melds`` field is for melds exposed by the other players, so those
    tiles can be removed from the remaining-tile counts without affecting the
    current player's hand decomposition.
    """

    hand: Hand
    visible_discards: tuple[Tile, ...] = ()
    visible_melds: tuple[Meld, ...] = ()
    active_players: tuple[int, ...] = (0, 1, 2, 3)
    player_index: int = 0
    last_event: SnapshotEvent = SnapshotEvent.NONE
    winning_tile: Tile | None = None
    qinghu_discard: Tile | None = None
    gang_just_occurred: bool = False
    last_wall_tile: bool = False
    reported_hu: bool = False
    wall_remaining_count: int | None = None

    def __post_init__(self) -> None:
        if any(player < 0 or player > 3 for player in self.active_players):
            raise ValueError("active player indexes must be between 0 and 3")
        if len(set(self.active_players)) != len(self.active_players):
            raise ValueError("active player indexes must be unique")
        if not 0 <= self.player_index <= 3:
            raise ValueError("player index must be between 0 and 3")
        counts_from_tiles(self._all_visible_tiles())
        if self.wall_remaining_count is not None:
            if self.wall_remaining_count <= 0:
                raise ValueError("wall remaining count must be positive")
            if self.wall_remaining_count > sum(self.remaining_tile_counts):
                raise ValueError("wall remaining count cannot exceed unknown tiles")

    @property
    def visible_tiles(self) -> tuple[Tile, ...]:
        """All known physical tiles, including the current player's hand."""

        return self._all_visible_tiles()

    @property
    def remaining_tile_counts(self) -> tuple[int, ...]:
        """Copies of each tile kind not present in this snapshot."""

        visible_counts = counts_from_tiles(self.visible_tiles)
        return tuple(COPIES_PER_TILE - count for count in visible_counts)

    @property
    def evaluation_context(self) -> EvaluationContext:
        method = {
            SnapshotEvent.NONE: None,
            SnapshotEvent.SELF_DRAW: WinMethod.SELF_DRAW,
            SnapshotEvent.DISCARD: WinMethod.DISCARD,
            SnapshotEvent.ROB_KONG: WinMethod.ROB_KONG,
        }[self.last_event]
        return EvaluationContext(
            win_method=method,
            winning_tile=self.winning_tile,
            qinghu_discard=self.qinghu_discard,
            gang_just_occurred=self.gang_just_occurred,
            last_wall_tile=self.last_wall_tile,
            reported_hu=self.reported_hu,
        )

    def _all_visible_tiles(self) -> tuple[Tile, ...]:
        concealed = tuple(
            tile
            for tile_id, count in enumerate(self.hand.concealed)
            for tile in [tile_from_id(tile_id)] * count
        )
        own_melds = tuple(tile for meld in self.hand.melds for tile in meld.tiles)
        other_melds = tuple(tile for meld in self.visible_melds for tile in meld.tiles)
        return concealed + own_melds + other_melds + self.visible_discards


def evaluate_snapshot(snapshot: BoardSnapshot) -> HandEvaluation:
    """Evaluate a snapshot without mutating or retaining any board state."""

    return evaluate_hand(snapshot.hand, snapshot.evaluation_context)
