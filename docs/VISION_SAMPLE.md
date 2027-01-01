# #9-A：固定圖片讀牌測試

這一階段只負責把圖片轉成可檢查的 `TileDetection[]`，不會自動判斷哪些牌屬於玩家手牌，也不會直接呼叫胡牌判定。這是刻意保留的人工確認邊界，避免影像誤判被默默當成合法牌局資料。

## 執行

第一次執行會安裝 optional vision dependencies，並從 Hugging Face 快取模型：

```bash
uv sync --extra vision
uv run --extra vision python scripts/detect_image.py docs/sample.JPG
```

也可以指定信心門檻或本地權重：

```bash
uv run --extra vision python scripts/detect_image.py \
  docs/sample.JPG --confidence 0.4 --image-size 1280

uv run --extra vision python scripts/detect_image.py \
  docs/sample.JPG --weights /path/to/model.pt
```

輸出是 JSON。每個 detection 都包含原始 label、信心度、bounding box，以及是否能對應到崇州斷掐勾使用的筒／條牌。萬子、字牌、花牌或未知 label 會保留在 `unsupported` 類別中，等待後續人工修正流程處理。

目前 adapter 明確使用 CPU 推論，因為 YOLO26 在 Apple MPS 上仍有相容性限制；在 Apple Silicon 上先以 CPU 完成穩定性驗證。

## 目前限制

- `docs/sample.JPG` 是整張牌桌照片；目前不會自動區分自己的手牌、牌牆、棄牌或其他玩家牌。
- 模型的偵測結果不是規則引擎輸入；必須在下一階段經過人工確認，才建立 `BoardSnapshot`。
- 模型權重不提交到 Git，會由 Hugging Face cache 管理。
- 這個 adapter 使用 [Mad4Mahjong YOLO26 Nano](https://huggingface.co/mad4mahjong/mad4mahjong-v2-yolo26-nano)。其模型卡標示為 AGPL-3.0，若未來產品化，需保留模型 credit 並重新確認授權要求。
