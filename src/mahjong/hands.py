"""Hand and exposed meld value objects."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterable

from .tiles import TILE_KIND_COUNT, Tile, counts_from_tiles


class MeldType(str, Enum):
    CHOW = "chow"
    PUNG = "pung"
    KONG = "kong"


@dataclass(frozen=True, slots=True)
class Meld:
    """An exposed meld; validation of legal actions belongs to the game state."""

    kind: MeldType
    tiles: tuple[Tile, ...]

    def __post_init__(self) -> None:
        expected = 4 if self.kind is MeldType.KONG else 3
        if len(self.tiles) != expected:
            raise ValueError(f"{self.kind.value} must contain {expected} tiles")


@dataclass(frozen=True, slots=True)
class Hand:
    """A player's concealed tiles and exposed melds."""

    concealed: tuple[int, ...]
    melds: tuple[Meld, ...] = ()

    def __post_init__(self) -> None:
        if len(self.concealed) != TILE_KIND_COUNT:
            raise ValueError("concealed counts must contain 18 entries")
        if any(count < 0 or count > 4 for count in self.concealed):
            raise ValueError("each tile count must be between 0 and 4")

    @classmethod
    def from_tiles(cls, tiles: Iterable[Tile], melds: Iterable[Meld] = ()) -> "Hand":
        return cls(counts_from_tiles(tiles), tuple(melds))

    @property
    def concealed_tile_count(self) -> int:
        return sum(self.concealed)

    @property
    def exposed_meld_count(self) -> int:
        return len(self.melds)
