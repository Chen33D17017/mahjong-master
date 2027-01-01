from mahjong.ui_adapter import analyze_gang_payload, analyze_payload, evaluate_payload, recommend_payload, snapshot_from_payload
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
        "winning_tile": {"suit": "tiao", "rank": 5},
    }
    result = evaluate_payload(payload)
    assert "456掐" in {fan["name"] for fan in result["fans"]}


def test_ui_payload_preserves_win_method_and_winning_tile() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 1}, {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 3},
            {"suit": "tong", "rank": 4}, {"suit": "tong", "rank": 5}, {"suit": "tong", "rank": 6},
            {"suit": "tiao", "rank": 7}, {"suit": "tiao", "rank": 8}, {"suit": "tiao", "rank": 9},
            {"suit": "tiao", "rank": 1}, {"suit": "tiao", "rank": 1},
        ],
        "last_event": "discard",
        "winning_tile": {"suit": "tiao", "rank": 1},
    }

    result = evaluate_payload(payload)

    assert result["win_method"] == "discard"
    assert result["winning_tile"] == {"suit": "tiao", "rank": 1}


def test_ui_payload_evaluates_qinghu_discard_fan() -> None:
    result = evaluate_payload({
        "hand": [
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 4}, {"suit": "tong", "rank": 4},
            {"suit": "tiao", "rank": 6}, {"suit": "tiao", "rank": 6},
            {"suit": "tong", "rank": 7}, {"suit": "tong", "rank": 7},
            {"suit": "tiao", "rank": 9},
        ],
        "last_event": "self_draw",
        "qinghu_discard": {"suit": "tiao", "rank": 9},
    })

    assert result["total_fan"] == 4
    assert {fan["name"] for fan in result["fans"]} == {"龍請", "斷幺九"}


def test_ui_payload_rejects_qinghu_on_discard() -> None:
    result = evaluate_payload({
        "hand": [
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 4}, {"suit": "tong", "rank": 4},
            {"suit": "tong", "rank": 6}, {"suit": "tong", "rank": 6},
            {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8},
            {"suit": "tong", "rank": 9},
        ],
        "last_event": "discard",
        "qinghu_discard": {"suit": "tong", "rank": 9},
    })

    assert not result["is_win"]
    assert result["winning_type"] == "none"


def test_ui_payload_serializes_m2a_effective_draws() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 1}, {"suit": "tong", "rank": 2}, {"suit": "tong", "rank": 3},
            {"suit": "tiao", "rank": 2}, {"suit": "tiao", "rank": 3},
            {"suit": "tiao", "rank": 7}, {"suit": "tiao", "rank": 7},
            {"suit": "tong", "rank": 9},
        ],
        "own_melds": [{"kind": "kong", "tiles": [{"suit": "tong", "rank": 8}] * 4}],
        "discards": [{"suit": "tiao", "rank": 1}] * 3 + [{"suit": "tiao", "rank": 4}],
    }

    results = analyze_payload(payload)
    target = next(item for item in results if item["discard"] == {"suit": "tong", "rank": 9})

    assert target["is_tenpai"]
    assert target["total_remaining_count"] == 4
    assert [
        (draw["tile"], draw["remaining_count"])
        for draw in target["effective_draws"]
    ] == [
        ({"suit": "tiao", "rank": 1}, 1),
        ({"suit": "tiao", "rank": 4}, 3),
    ]


def test_ui_payload_serializes_m2b_gang_replacement_draws() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8},
            {"suit": "tong", "rank": 8}, {"suit": "tong", "rank": 8},
            {"suit": "tong", "rank": 1}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 3}, {"suit": "tiao", "rank": 2},
            {"suit": "tiao", "rank": 3}, {"suit": "tiao", "rank": 7},
            {"suit": "tiao", "rank": 7},
        ]
    }

    results = analyze_gang_payload(payload)

    assert len(results) == 1
    assert results[0]["gang"] == {"suit": "tong", "rank": 8, "kind": "concealed"}
    winning = [draw for draw in results[0]["replacement_draws"] if draw["is_win"]]
    assert {
        (draw["tile"]["suit"], draw["tile"]["rank"])
        for draw in winning
    } == {("tiao", 1), ("tiao", 4)}
    assert all(any(fan["name"] == "杠上花" for fan in draw["fans"]) for draw in winning)


def test_ui_payload_recommends_best_discard_with_explainable_metrics() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 1}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 3}, {"suit": "tiao", "rank": 2},
            {"suit": "tiao", "rank": 3}, {"suit": "tiao", "rank": 7},
            {"suit": "tiao", "rank": 7}, {"suit": "tong", "rank": 9},
        ],
        "own_melds": [{"kind": "kong", "tiles": [{"suit": "tong", "rank": 8}] * 4}],
        "discards": [{"suit": "tiao", "rank": 1}] * 3 + [{"suit": "tiao", "rank": 4}],
    }

    result = recommend_payload(payload)

    assert result["best_discard"]["discard"] == {"suit": "tong", "rank": 9}
    assert result["best_discard"]["is_tenpai"]
    assert result["best_discard"]["total_remaining_count"] == 4
    assert [draw["tile"] for draw in result["best_discard"]["effective_tiles"]] == [
        {"suit": "tiao", "rank": 1},
        {"suit": "tiao", "rank": 4},
    ]
    assert result["gang_options"] == []


def test_ui_payload_calculates_exact_one_draw_probability() -> None:
    payload = {
        "hand": [
            {"suit": "tong", "rank": 1}, {"suit": "tong", "rank": 2},
            {"suit": "tong", "rank": 3}, {"suit": "tiao", "rank": 2},
            {"suit": "tiao", "rank": 3}, {"suit": "tiao", "rank": 7},
            {"suit": "tiao", "rank": 7}, {"suit": "tong", "rank": 9},
        ],
        "own_melds": [{"kind": "kong", "tiles": [{"suit": "tong", "rank": 8}] * 4}],
        "discards": [{"suit": "tiao", "rank": 1}] * 3 + [{"suit": "tiao", "rank": 4}],
        "wall_remaining_count": 30,
    }

    from mahjong.ui_adapter import probability_payload

    result = probability_payload(payload)
    best = result["discard_options"][0]

    assert result["wall_remaining_count"] == 30
    assert best["discard"] == {"suit": "tong", "rank": 9}
    assert best["effective_tile_count"] == 4
    assert best["effective_probability"] == 4 / 30
    assert [draw["probability"] for draw in best["effective_tiles"]] == [1 / 30, 3 / 30]
