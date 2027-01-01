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
        if self.kind is MeldType.CHOW:
            ordered = tuple(sorted(self.tiles))
            if len({tile.suit for tile in ordered}) != 1 or tuple(tile.rank for tile in ordered) != (ordered[0].rank, ordered[0].rank + 1, ordered[0].rank + 2):
                raise ValueError("a chow must contain three consecutive tiles of one suit")
        elif len({tile for tile in self.tiles}) != 1:
            raise ValueError(f"a {self.kind.value} must contain identical tiles")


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
        meld_tuple = tuple(melds)
        concealed = counts_from_tiles(tiles)
        combined = list(concealed)
        for meld in meld_tuple:
            for tile in meld.tiles:
                combined[tile.tile_id] += 1
                if combined[tile.tile_id] > 4:
                    raise ValueError(f"too many copies of {tile}")
        return cls(concealed, meld_tuple)

    @property
    def concealed_tile_count(self) -> int:
        return sum(self.concealed)

    @property
    def exposed_meld_count(self) -> int:
        return len(self.melds)

    @property
    def structural_tile_count(self) -> int:
        """Count a kong as one three-tile meld for hand-structure purposes."""

        return self.concealed_tile_count + sum(3 if meld.kind is MeldType.KONG else len(meld.tiles) for meld in self.melds)
