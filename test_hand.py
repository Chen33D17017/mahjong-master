"""Interactive helper for trying the M1 hand evaluator.

Run from the repository root with:

    uv run python test_hand.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# Make this file runnable directly without installing the package first.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from mahjong.evaluator import EvaluationContext, evaluate_hand
from mahjong.hands import Hand
from mahjong.patterns import FAN_VALUES, Fan
from mahjong.settlement import WinMethod
from mahjong.tiles import Suit, Tile


FAN_NAMES = {
    Fan.PING_HU: "平胡",
    Fan.DUANYAOJIU: "斷幺九",
    Fan.DUI_DUI_HU: "對對胡",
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


def parse_tiles(text: str) -> list[Tile]:
    """Parse groups such as ``222筒 555筒 888條 88筒``."""

    tiles: list[Tile] = []
    for token in text.replace(",", " ").split():
        match = re.fullmatch(r"([1-9]+)(筒|筒子|m|條|条|t|s)", token)
        if not match:
            raise ValueError(f"看不懂牌面：{token}（例如：222筒 555筒 888條 88筒）")
        digits, suit_text = match.groups()
        suit = Suit.TONG if suit_text in {"筒", "筒子", "m"} else Suit.TIAO
        tiles.extend(Tile(suit, int(rank)) for rank in digits)
    return tiles


def parse_python_tiles(text: str) -> list[Tile]:
    """Parse the Python-style Tile/Suit list used in the API documentation."""

    matches = re.findall(r"Tile\(Suit\.(TONG|TIAO),\s*([1-9])\)", text)
    if not matches:
        raise ValueError("找不到 Tile(Suit.TONG/TIAO, rank) 牌面")
    return [
        Tile(Suit[suit_name], int(rank))
        for suit_name, rank in matches
    ]


def ask_yes_no(question: str) -> bool:
    answer = input(f"{question}（y/N）：").strip().lower()
    return answer in {"y", "yes", "是", "有"}


def main() -> None:
    print("崇州斷掐勾麻將｜單手牌胡牌與番數判定")
    print("牌面範例：222筒 555筒 888條 88筒")
    print("也可以貼上 docs 裡的 Python Tile 清單；貼完後輸入空白行。")
    print()

    try:
        first_line = input("請輸入手牌：").strip()
        if first_line.startswith("tiles") or "Tile(" in first_line:
            lines = [first_line]
            while True:
                line = input()
                if not line.strip():
                    break
                lines.append(line)
            tiles = parse_python_tiles("\n".join(lines))
        else:
            tiles = parse_tiles(first_line)
        hand = Hand.from_tiles(tiles)
    except (ValueError, EOFError) as error:
        print(f"輸入錯誤：{error}")
        return

    if hand.structural_tile_count != 11:
        print(f"目前請輸入 11 張結構牌；你輸入的是 {hand.structural_tile_count} 張。")
        return

    self_draw = ask_yes_no("這次是自摸嗎")
    robbed_kong = ask_yes_no("這次是搶杠胡嗎") if not self_draw else False
    gang_just_occurred = ask_yes_no("剛剛有杠嗎")
    last_wall_tile = ask_yes_no("這是海底最後一張嗎")
    reported_hu = ask_yes_no("這是報胡嗎")

    if robbed_kong:
        win_method = WinMethod.ROB_KONG
    elif self_draw:
        win_method = WinMethod.SELF_DRAW
    else:
        win_method = WinMethod.DISCARD

    result = evaluate_hand(
        hand,
        EvaluationContext(
            win_method=win_method,
            gang_just_occurred=gang_just_occurred,
            last_wall_tile=last_wall_tile,
            reported_hu=reported_hu,
        ),
    )

    print("\n--- 判定結果 ---")
    if not result.is_win:
        print("胡牌：否")
        return

    type_names = {
        "standard": "普通胡",
        "qinghu": "請胡",
        "long_qing": "龍請",
    }
    print("胡牌：是")
    print(f"牌型：{type_names[result.winning_type.value]}")
    print(f"番數：{result.total_fan} 番")
    fan_text = "、".join(
        f"{FAN_NAMES[fan]}（{FAN_VALUES[fan]}番）" for fan in result.fans
    )
    print(f"番型：{fan_text}")
    if self_draw and result.total_fan == 0:
        print("提醒：0 番自摸依規則不允許；結算時會被拒絕。")


if __name__ == "__main__":
    main()
