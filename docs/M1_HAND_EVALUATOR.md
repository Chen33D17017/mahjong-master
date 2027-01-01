# M1-F：單手牌評估器

`mahjong.evaluator.evaluate_hand()` 是目前提供給上層使用的單手牌 API。
它只評估已經整理好的牌，不負責影像辨識、摸打流程或機率模擬。

```python
from mahjong.evaluator import evaluate_hand
from mahjong.hands import Hand
from mahjong.tiles import Suit, Tile

tiles = [
    Tile(Suit.TONG, 2), Tile(Suit.TONG, 2), Tile(Suit.TONG, 2),
    Tile(Suit.TONG, 5), Tile(Suit.TONG, 5), Tile(Suit.TONG, 5),
    Tile(Suit.TIAO, 8), Tile(Suit.TIAO, 8), Tile(Suit.TIAO, 8),
    Tile(Suit.TONG, 8), Tile(Suit.TONG, 8),
]

result = evaluate_hand(Hand.from_tiles(tiles))
result.is_win       # True
result.winning_type # WinningType.STANDARD
result.fans         # (Fan.DUI_DUI_HU, Fan.JIANG_DUI)
result.total_fan    # 4
```

`result.is_win` 為 `False` 時，`winning_type` 是 `NONE`，番型為空，總番數為 0。

## 直接試玩

專案根目錄有互動腳本 `test_hand.py`，不需要先寫 Python 程式：

```bash
uv run python test_hand.py
```

接著貼上牌面，例如 `222筒 555筒 888條 88筒`，再依提示回答自摸、杠後、海底與報胡狀態即可。

## 事件番

杠上花、杠上炮、搶杠胡、海底撈月與報胡不是單靠牌面可以推導的資訊，呼叫端要透過 `EvaluationContext` 明確提供：

```python
from mahjong.evaluator import EvaluationContext
from mahjong.settlement import WinMethod

result = evaluate_hand(
    hand,
    EvaluationContext(
        win_method=WinMethod.SELF_DRAW,
        gang_just_occurred=True,
    ),
)
```

評估器會優先處理請胡／龍請；普通胡牌有多個合法拆法時，選擇番數最高的拆法。自摸時每個 `456` 順子會加 1 番；點炮與搶杠胡不計此番。0 番自摸是否合法仍由結算層依 `WinMethod` 執行，評估器本身只回報牌型與番數。
