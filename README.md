# Mahjong Assistant

四川成都／崇州麻將牌效分析與影像辨識輔助系統。

## 開發環境

本專案使用 [uv](https://docs.astral.sh/uv/) 管理 Python 版本、虛擬環境與依賴。

```bash
uv sync --dev
uv run pytest
```

新增正式依賴：

```bash
uv add <package>
```

新增開發依賴：

```bash
uv add --dev <package>
```

專案規劃請參考 [docs/ROADMAP.md](docs/ROADMAP.md)，規則確認請參考 [docs/RULES_QUESTIONNAIRE.md](docs/RULES_QUESTIONNAIRE.md)。

固定圖片讀牌測試請參考 [docs/VISION_SAMPLE.md](docs/VISION_SAMPLE.md)。影像辨識依賴是 optional，不安裝也不影響規則引擎。
