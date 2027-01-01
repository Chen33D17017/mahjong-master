"""Basic concealed-hand winning detection."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from .hands import Hand, Meld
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
    exposed_melds: tuple[Meld, ...] = ()


def find_standard_decompositions(
    tiles: Iterable[Tile] | Hand,
    melds: Iterable[Meld] = (),
) -> tuple[StandardDecomposition, ...]:
    """Return ordinary 3-meld-plus-pair decompositions.

    A kong counts as one structural meld even though it contains four physical
    tiles. Exposed melds are fixed and only the concealed tiles are decomposed.
    """

    if isinstance(tiles, Hand):
        counts = tiles.concealed
        exposed_melds = tiles.melds
    else:
        exposed_melds = tuple(melds)
        counts = counts_from_tiles(tiles)
    required_concealed = 11 - 3 * len(exposed_melds)
    if sum(counts) != required_concealed:
        return ()

    required_melds = 3 - len(exposed_melds)
    if required_melds < 0:
        return ()

    results: list[StandardDecomposition] = []
    for pair_id, count in enumerate(counts):
        if count < 2:
            continue
        remaining = list(counts)
        remaining[pair_id] -= 2
        meld_sets = _meld_decompositions(tuple(remaining), required_melds)
        pair_tile = tile_from_id(pair_id)
        for melds in meld_sets:
            results.append(
                StandardDecomposition(
                    pair=(pair_tile, pair_tile),
                    melds=tuple(MeldPattern(tuple(tile_from_id(i) for i in meld)) for meld in melds),
                    exposed_melds=exposed_melds,
                )
            )
    return tuple(results)


def is_standard_win(tiles: Iterable[Tile] | Hand, melds: Iterable[Meld] = ()) -> bool:
    return bool(find_standard_decompositions(tiles, melds))


@lru_cache(maxsize=None)
def _meld_decompositions(counts: tuple[int, ...], meld_count: int) -> tuple[tuple[tuple[int, ...], ...], ...]:
    remaining_total = sum(counts)
    if remaining_total == 0 and meld_count == 0:
        return ((),)
    if remaining_total != meld_count * 3:
        return ()

    first = next((index for index, count in enumerate(counts) if count), None)
    assert first is not None
    results: list[tuple[tuple[int, ...], ...]] = []

    if counts[first] >= 3:
        next_counts = list(counts)
        next_counts[first] -= 3
        for rest in _meld_decompositions(tuple(next_counts), meld_count - 1):
            results.append(((first, first, first),) + rest)

    rank = first % 9
    if rank <= 6 and first + 1 < TILE_KIND_COUNT and first + 2 < TILE_KIND_COUNT:
        same_suit = first // 9 == (first + 1) // 9 == (first + 2) // 9
        if same_suit and counts[first + 1] and counts[first + 2]:
            next_counts = list(counts)
            next_counts[first] -= 1
            next_counts[first + 1] -= 1
            next_counts[first + 2] -= 1
            for rest in _meld_decompositions(tuple(next_counts), meld_count - 1):
                results.append(((first, first + 1, first + 2),) + rest)

    return tuple(results)


def _qinghu_discards(counts: tuple[int, ...]) -> tuple[int, ...]:
    if sum(counts) != 11:
        return ()
    candidates: list[int] = []
    for discard_id, count in enumerate(counts):
        if not count:
            continue
        remaining = list(counts)
        remaining[discard_id] -= 1
        if all(value % 2 == 0 for value in remaining) and sum(value // 2 for value in remaining) == 5:
            candidates.append(discard_id)
    return tuple(candidates)


def qinghu_discards(hand: Hand | Iterable[Tile]) -> tuple[Tile, ...]:
    """Return discard choices that leave five pairs for a Qinghu declaration."""

    if isinstance(hand, Hand):
        if hand.melds:
            return ()
        counts = hand.concealed
    else:
        counts = counts_from_tiles(hand)
    return tuple(tile_from_id(value) for value in _qinghu_discards(counts))


def is_qinghu(hand: Hand | Iterable[Tile]) -> bool:
    return bool(qinghu_discards(hand))


def is_long_qinghu(hand: Hand | Iterable[Tile]) -> bool:
    if isinstance(hand, Hand):
        if hand.melds:
            return False
        counts = hand.concealed
    else:
        counts = counts_from_tiles(hand)
    return bool(_qinghu_discards(counts)) and any(count == 4 for count in counts)


def is_clean_qinghu(hand: Hand | Iterable[Tile]) -> bool:
    if isinstance(hand, Hand):
        if hand.melds:
            return False
        counts = hand.concealed
    else:
        counts = counts_from_tiles(hand)
    if not _qinghu_discards(counts):
        return False
    used_suits = {index // 9 for index, count in enumerate(counts) if count}
    return len(used_suits) == 1
