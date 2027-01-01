"""Fan patterns that can be determined from a completed hand."""

from dataclasses import dataclass
from enum import Enum
from typing import Iterable

from .hands import Hand, MeldType
from .tiles import Tile, counts_from_tiles, tile_from_id
from .winning import (
    StandardDecomposition,
    find_standard_decompositions,
    is_qinghu,
    is_long_qinghu,
    qinghu_discards,
)


class Fan(str, Enum):
    PING_HU = "ping_hu"
    DUANYAOJIU = "duanyaojiu"
    GEN = "gen"
    QIANG_GANG_HU = "qiang_gang_hu"
    GANG_SHANG_PAO = "gang_shang_pao"
    GANG_SHANG_HUA = "gang_shang_hua"
    HAI_DI_LAO_YUE = "hai_di_lao_yue"
    JIN_GOU_DIAO = "jin_gou_diao"
    QIA_456 = "qia_456"
    QING_YI_SE = "qing_yi_se"
    JIANG_DUI = "jiang_dui"
    QING_HU = "qing_hu"
    LONG_QING = "long_qing"
    BAO_HU = "bao_hu"


FAN_VALUES: dict[Fan, int] = {
    Fan.PING_HU: 0,
    Fan.DUANYAOJIU: 1,
    Fan.GEN: 1,
    Fan.GANG_SHANG_PAO: 1,
    Fan.GANG_SHANG_HUA: 2,
    Fan.QIANG_GANG_HU: 1,
    Fan.HAI_DI_LAO_YUE: 1,
    Fan.JIN_GOU_DIAO: 0,
    Fan.QIA_456: 1,
    Fan.QING_YI_SE: 2,
    Fan.JIANG_DUI: 2,
    Fan.QING_HU: 2,
    Fan.LONG_QING: 3,
    Fan.BAO_HU: 2,
}

FAN_NAMES: dict[Fan, str] = {
    Fan.PING_HU: "平胡",
    Fan.DUANYAOJIU: "斷幺九",
    Fan.GEN: "根",
    Fan.QIANG_GANG_HU: "搶杠胡",
    Fan.GANG_SHANG_PAO: "杠上炮",
    Fan.GANG_SHANG_HUA: "杠上花",
    Fan.HAI_DI_LAO_YUE: "海底撈月",
    Fan.JIN_GOU_DIAO: "金鉤釣",
    Fan.QIA_456: "456掐",
    Fan.QING_YI_SE: "清一色",
    Fan.JIANG_DUI: "將對",
    Fan.QING_HU: "請胡",
    Fan.LONG_QING: "龍請",
    Fan.BAO_HU: "報胡",
}


@dataclass(frozen=True, slots=True)
class FanResult:
    fans: tuple[Fan, ...]

    @property
    def total_fan(self) -> int:
        return sum(FAN_VALUES[fan] for fan in self.fans)

    @property
    def fan_values(self) -> dict[Fan, int]:
        return {fan: FAN_VALUES[fan] for fan in self.fans}


def evaluate_standard_fans(hand: Hand, decomposition: StandardDecomposition | None = None) -> FanResult:
    decompositions = find_standard_decompositions(hand)
    if decomposition is None:
        if not decompositions:
            raise ValueError("hand is not a standard winning hand")
        decomposition = decompositions[0]
    elif decomposition not in decompositions:
        raise ValueError("decomposition does not match the hand")

    all_tiles = _all_physical_tiles(hand)
    counts = counts_from_tiles(all_tiles)
    fans: list[Fan] = []

    if all(tile.rank not in (1, 9) for tile in all_tiles):
        fans.append(Fan.DUANYAOJIU)

    if _is_all_pungs(decomposition) and all(tile.rank in (2, 5, 8) for tile in all_tiles):
        fans.append(Fan.JIANG_DUI)

    root_count = sum(count // 4 for count in counts)
    fans.extend([Fan.GEN] * root_count)

    if len({tile.suit for tile in all_tiles}) == 1:
        fans.append(Fan.QING_YI_SE)

    if not fans:
        fans.append(Fan.PING_HU)
    return FanResult(tuple(fans))


def evaluate_qinghu_fans(
    hand: Hand | Iterable[Tile],
    qinghu_discard: Tile | None = None,
) -> FanResult:
    normalized = hand if isinstance(hand, Hand) else tuple(hand)
    if not is_qinghu(normalized):
        raise ValueError("hand is not a Qinghu hand")
    tiles = tuple(_all_physical_tiles(normalized)) if isinstance(normalized, Hand) else normalized
    if qinghu_discard is not None:
        if qinghu_discard not in qinghu_discards(tiles):
            raise ValueError("qinghu_discard must leave five pairs")
        remaining = list(tiles)
        remaining.remove(qinghu_discard)
        if all(tile.rank not in (1, 9) for tile in remaining):
            base = Fan.LONG_QING if is_long_qinghu(tiles) else Fan.QING_HU
            return FanResult((base, Fan.DUANYAOJIU))
    if is_long_qinghu(normalized):
        return FanResult((Fan.LONG_QING,))
    return FanResult((Fan.QING_HU,))


def _all_physical_tiles(hand: Hand) -> tuple[Tile, ...]:
    concealed = tuple(tile for index, count in enumerate(hand.concealed) for tile in [tile_from_id(index)] * count)
    exposed = tuple(tile for meld in hand.melds for tile in meld.tiles)
    return concealed + exposed


def _is_all_pungs(decomposition: StandardDecomposition) -> bool:
    if any(meld.tiles[0] != meld.tiles[-1] for meld in decomposition.melds):
        return False
    return all(meld.kind is not MeldType.CHOW for meld in decomposition.exposed_melds)
