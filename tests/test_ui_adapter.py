from mahjong.ui_adapter import evaluate_payload, snapshot_from_payload
from mahjong.tiles import Suit, Tile


def test_ui_payload_evaluates_the_sample_hand() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 5}, {"suit": "tong", "rank": 5}, {"suit": "tong", "rank": 5},
            {"suit": "tiao", "rank": 8}, {"suit": "tiao", "rank": 8}, {"suit": "tiao", "rank": 8},
            {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8},
        ]
    }
    result = evaluate_payload(payload)
    assert result["is_win"]
    assert result["total_fan"] == 3
    assert {fan["name"] for fan in result["fans"]} == {"斷幺九", "將對"}


def test_ui_payload_includes_own_and_other_melds_in_snapshot() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 3}, {"suit": "tong", "rank": 4},
            {"suit": "tong", "rank": 5}, {"suit": "tong", "rank": 6}, {"suit": "tong", "rank": 7},
            {"suit": "tiao", "rank": 9}, {"suit": "tiao", "rank": 9},
        ],
        "own_melds": [{"kind": "pung", "tiles": [{"suit": "tong", "rank": 1}] * 3}],
        "visible_melds": [{"kind": "pung", "tiles": [{"suit": "tiao", "rank": 8}] * 3}],
        "discards": [{"suit": "tiao", "rank": 1}],
    }
    snapshot = snapshot_from_payload(payload)
    assert snapshot.hand.exposed_meld_count == 1
    assert len(snapshot.visible_tiles) == 15
    assert snapshot.remaining_tile_counts[Tile(Suit.TIAO, 8).tile_id] == 1


def test_ui_payload_returns_chinese_name_for_qia_456() -> None:
    payload = {
        "hand": [
            {"suit": "tiao", "rank": 3}, {"suit": "tiao", "rank": 4}, {"suit": "tiao", "rank": 5},
            {"suit": "tiao", "rank": 4}, {"suit": "tiao", "rank": 5}, {"suit": "tiao", "rank": 6},
            {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8},
            {"suit": "tiao", "rank": 7}, {"suit": "tiao", "rank": 7},
        ],
        "last_event": "self_draw",
    }
    result = evaluate_payload(payload)
    assert "456掐" in {fan["name"] for fan in result["fans"]}
