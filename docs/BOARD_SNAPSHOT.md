# BoardSnapshot

`BoardSnapshot` 是規則分析的 stateless 輸入。它描述「現在看得到的場面」，不需要先重播整局摸牌、打牌或碰杠流程。

```python
from mahjong.snapshot import BoardSnapshot, SnapshotEvent, evaluate_snapshot

snapshot = BoardSnapshot(
    hand=hand,                         # 暗手 + 自己的碰／杠
    visible_discards=discarded_tiles,  # 場上已知棄牌
    visible_melds=other_players_melds,  # 其他玩家已亮出的碰／杠
    active_players=(0, 1, 3),
    player_index=0,
    last_event=SnapshotEvent.SELF_DRAW,
)

result = evaluate_snapshot(snapshot)
```

`BoardSnapshot` 是 immutable value object。`visible_tiles` 會合併自己暗手、自己的明牌、其他玩家明牌與棄牌；`remaining_tile_counts` 會依 72 張牌組計算目前仍未出現的各牌數量。

`SnapshotEvent` 只記錄分析需要的最近事件：`NONE`、`SELF_DRAW`、`DISCARD`、`ROB_KONG`。杠後、海底、報胡則由同一個 snapshot 的布林欄位明確傳入。

目前不包含完整牌局狀態轉移；同一個 snapshot 重複分析會得到相同結果。
