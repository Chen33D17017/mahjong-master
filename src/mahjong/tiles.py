"""Tile types and the 72-tile Chongzhou Duankagou tile set."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class Suit(str, Enum):
    TONG = "tong"
    TIAO = "tiao"


@dataclass(frozen=True, slots=True, order=True)
class Tile:
    """A tile kind. Physical copies of the same kind are interchangeable."""

    suit: Suit
    rank: int

    def __post_init__(self) -> None:
        if not 1 <= self.rank <= 9:
            raise ValueError("tile rank must be between 1 and 9")

    @property
    def tile_id(self) -> int:
        return tile_id(self)

    def __str__(self) -> str:
        return f"{self.rank}{'筒' if self.suit is Suit.TONG else '條'}"


TILE_KIND_COUNT = 18
COPIES_PER_TILE = 4


def tile_id(tile: Tile) -> int:
    """Return a compact id: 1-9 tong -> 0-8, 1-9 tiao -> 9-17."""

    suit_offset = 0 if tile.suit is Suit.TONG else 9
    return suit_offset + tile.rank - 1


def tile_from_id(value: int) -> Tile:
    if not 0 <= value < TILE_KIND_COUNT:
        raise ValueError("tile id must be between 0 and 17")
    suit = Suit.TONG if value < 9 else Suit.TIAO
    return Tile(suit, value % 9 + 1)


def full_wall() -> tuple[Tile, ...]:
    """Return all 72 physical tiles in deterministic order."""

    return tuple(
        Tile(suit, rank)
        for suit in Suit
        for rank in range(1, 10)
        for _ in range(COPIES_PER_TILE)
    )


def counts_from_tiles(tiles: Iterable[Tile]) -> tuple[int, ...]:
    counts = [0] * TILE_KIND_COUNT
    for tile in tiles:
        counts[tile.tile_id] += 1
        if counts[tile.tile_id] > COPIES_PER_TILE:
            raise ValueError(f"too many copies of {tile}")
    return tuple(counts)


def tiles_from_ids(values: Iterable[int]) -> tuple[Tile, ...]:
    return tuple(tile_from_id(value) for value in values)
