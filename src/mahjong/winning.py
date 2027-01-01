"""Basic concealed-hand winning detection."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from .tiles import TILE_KIND_COUNT, Tile, counts_from_tiles, tile_from_id


@dataclass(frozen=True, slots=True)
class MeldPattern:
    """A resolved concealed meld, represented by its tile kinds."""

    tiles: tuple[Tile, ...]


@dataclass(frozen=True, slots=True)
class StandardDecomposition:
    """One way to decompose an 11-tile hand into three melds and a pair."""

    pair: tuple[Tile, Tile]
    melds: tuple[MeldPattern, MeldPattern, MeldPattern]


def find_standard_decompositions(tiles: Iterable[Tile]) -> tuple[StandardDecomposition, ...]:
    """Return all ordinary 3-meld-plus-pair decompositions for an 11-tile hand."""

    counts = counts_from_tiles(tiles)
    if sum(counts) != 11:
        return ()

    results: list[StandardDecomposition] = []
    for pair_id, count in enumerate(counts):
        if count < 2:
            continue
        remaining = list(counts)
        remaining[pair_id] -= 2
        meld_sets = _meld_decompositions(tuple(remaining))
        pair_tile = tile_from_id(pair_id)
        for melds in meld_sets:
            results.append(
                StandardDecomposition(
                    pair=(pair_tile, pair_tile),
                    melds=tuple(MeldPattern(tuple(tile_from_id(i) for i in meld)) for meld in melds),
                )
            )
    return tuple(results)


def is_standard_win(tiles: Iterable[Tile]) -> bool:
    return bool(find_standard_decompositions(tiles))


@lru_cache(maxsize=None)
def _meld_decompositions(counts: tuple[int, ...]) -> tuple[tuple[tuple[int, ...], ...], ...]:
    remaining_total = sum(counts)
    if remaining_total == 0:
        return ((),)
    if remaining_total % 3 != 0:
        return ()

    first = next((index for index, count in enumerate(counts) if count), None)
    assert first is not None
    results: list[tuple[tuple[int, ...], ...]] = []

    if counts[first] >= 3:
        next_counts = list(counts)
        next_counts[first] -= 3
        for rest in _meld_decompositions(tuple(next_counts)):
            results.append(((first, first, first),) + rest)

    rank = first % 9
    if rank <= 6 and first + 1 < TILE_KIND_COUNT and first + 2 < TILE_KIND_COUNT:
        same_suit = first // 9 == (first + 1) // 9 == (first + 2) // 9
        if same_suit and counts[first + 1] and counts[first + 2]:
            next_counts = list(counts)
            next_counts[first] -= 1
            next_counts[first + 1] -= 1
            next_counts[first + 2] -= 1
            for rest in _meld_decompositions(tuple(next_counts)):
                results.append(((first, first + 1, first + 2),) + rest)

    return tuple(results)
