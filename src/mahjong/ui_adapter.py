"""JSON adapter used by the lightweight local board UI."""

from collections.abc import Mapping
from typing import Any

from .hands import Hand, Meld, MeldType
from .analysis import analyze_snapshot
from .gang_analysis import analyze_gang_snapshot
from .recommendation import recommend_snapshot
from .snapshot import BoardSnapshot, SnapshotEvent, evaluate_snapshot
from .tiles import Suit, Tile
from .patterns import FAN_NAMES, FAN_VALUES
from .probability import analyze_probability


def snapshot_from_payload(payload: Mapping[str, Any]) -> BoardSnapshot:
    """Build a validated BoardSnapshot from the UI JSON payload."""

    own_melds = tuple(_meld_from_payload(item) for item in payload.get("own_melds", ()))
    hand = Hand.from_tiles(
        (_tile_from_payload(item) for item in payload.get("hand", ())),
        own_melds,
    )
    return BoardSnapshot(
        hand=hand,
        visible_discards=tuple(_tile_from_payload(item) for item in payload.get("discards", ())),
        visible_melds=tuple(_meld_from_payload(item) for item in payload.get("visible_melds", ())),
        active_players=tuple(payload.get("active_players", (0, 1, 2, 3))),
        player_index=int(payload.get("player_index", 0)),
        last_event=SnapshotEvent(payload.get("last_event", SnapshotEvent.NONE.value)),
        winning_tile=(
            _tile_from_payload(payload["winning_tile"])
            if payload.get("winning_tile") is not None
            else None
        ),
        qinghu_discard=(
            _tile_from_payload(payload["qinghu_discard"])
            if payload.get("qinghu_discard") is not None
            else None
        ),
        gang_just_occurred=bool(payload.get("gang_just_occurred", False)),
        last_wall_tile=bool(payload.get("last_wall_tile", False)),
        reported_hu=bool(payload.get("reported_hu", False)),
        wall_remaining_count=(
            int(payload["wall_remaining_count"])
            if payload.get("wall_remaining_count") is not None
            else None
        ),
    )


def evaluate_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    snapshot = snapshot_from_payload(payload)
    result = evaluate_snapshot(snapshot)
    return {
        "is_win": result.is_win,
        "winning_type": result.winning_type.value,
        "win_method": snapshot.evaluation_context.win_method.value if snapshot.evaluation_context.win_method else None,
        "winning_tile": _tile_to_payload(snapshot.winning_tile),
        "qinghu_discard": _tile_to_payload(snapshot.qinghu_discard),
        "total_fan": result.total_fan,
        "fans": [
            {"name": FAN_NAMES[fan], "value": FAN_VALUES[fan]}
            for fan in result.fans
        ],
        "remaining_tile_counts": snapshot.remaining_tile_counts,
    }


def analyze_payload(payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Serialize M2-A one-discard analysis for the local UI."""

    snapshot = snapshot_from_payload(payload)
    return [
        {
            "discard": {
                "suit": result.discarded_tile.suit.value,
                "rank": result.discarded_tile.rank,
            },
            "is_tenpai": result.is_tenpai,
            "effective_kind_count": result.effective_kind_count,
            "total_remaining_count": result.total_remaining_count,
            "effective_draws": [
                {
                    "tile": {
                        "suit": draw.tile.suit.value,
                        "rank": draw.tile.rank,
                    },
                    "remaining_count": draw.remaining_count,
                    "winning_type": draw.evaluation.winning_type.value,
                    "total_fan": draw.evaluation.total_fan,
                    "fans": [
                        {"name": fan.value, "value": draw.evaluation.fan_result.fan_values[fan]}
                        for fan in draw.evaluation.fans
                    ],
                }
                for draw in result.effective_draws
            ],
        }
        for result in analyze_snapshot(snapshot)
    ]


def analyze_gang_payload(payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Serialize M2-B gang and replacement-draw analysis for the UI."""

    snapshot = snapshot_from_payload(payload)
    return [
        {
            "gang": {
                "suit": analysis.candidate.tile.suit.value,
                "rank": analysis.candidate.tile.rank,
                "kind": analysis.candidate.kind,
            },
            "total_remaining_count": analysis.total_remaining_count,
            "winning_replacement_count": len(analysis.winning_replacements),
            "replacement_draws": [
                {
                    "tile": _tile_to_payload(item.tile),
                    "remaining_count": item.remaining_count,
                    "is_win": item.evaluation.is_win,
                    "winning_type": item.evaluation.winning_type.value,
                    "total_fan": item.evaluation.total_fan,
                    "fans": [
                        {"name": FAN_NAMES[fan], "value": FAN_VALUES[fan]}
                        for fan in item.evaluation.fans
                    ],
                    "next_discards": [
                        {
                            "discard": _tile_to_payload(discard.discarded_tile),
                            "is_tenpai": discard.is_tenpai,
                            "total_remaining_count": discard.total_remaining_count,
                            "effective_draws": [
                                {
                                    "tile": _tile_to_payload(draw.tile),
                                    "remaining_count": draw.remaining_count,
                                }
                                for draw in discard.effective_draws
                            ],
                        }
                        for discard in item.next_discards
                    ],
                }
                for item in analysis.replacements
            ],
        }
        for analysis in analyze_gang_snapshot(snapshot)
    ]


def recommend_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Serialize M2-C ranked discard and gang recommendations."""

    result = recommend_snapshot(snapshot_from_payload(payload))

    def discard_item(item: Any) -> dict[str, Any]:
        analysis = item.analysis
        return {
            "discard": _tile_to_payload(analysis.discarded_tile),
            "is_tenpai": analysis.is_tenpai,
            "effective_kind_count": analysis.effective_kind_count,
            "total_remaining_count": analysis.total_remaining_count,
            "winning_remaining_count": item.winning_remaining_count,
            "max_fan": item.max_fan,
            "max_fan_names": list(item.max_fan_names),
            "reason": item.reason,
            "effective_tiles": [
                {
                    "tile": _tile_to_payload(draw.tile),
                    "remaining_count": draw.remaining_count,
                    "total_fan": draw.evaluation.total_fan,
                    "fans": [FAN_NAMES[fan] for fan in draw.evaluation.fans],
                }
                for draw in analysis.effective_draws
            ],
        }

    def gang_item(item: Any) -> dict[str, Any]:
        analysis = item.analysis
        return {
            "gang": {
                "suit": analysis.candidate.tile.suit.value,
                "rank": analysis.candidate.tile.rank,
                "kind": analysis.candidate.kind,
            },
            "total_remaining_count": analysis.total_remaining_count,
            "winning_replacement_count": len(analysis.winning_replacements),
            "winning_remaining_count": item.winning_remaining_count,
            "max_fan": item.max_fan,
            "max_fan_names": list(item.max_fan_names),
            "reason": item.reason,
        }

    return {
        "best_discard": discard_item(result.best_discard) if result.best_discard else None,
        "discard_options": [discard_item(item) for item in result.discard_options],
        "best_gang": gang_item(result.best_gang) if result.best_gang else None,
        "gang_options": [gang_item(item) for item in result.gang_options],
    }


def probability_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Serialize M3-A exact one-draw probabilities for the local UI."""

    result = analyze_probability(snapshot_from_payload(payload))

    def discard_item(item: Any) -> dict[str, Any]:
        analysis = item.analysis
        return {
            "discard": _tile_to_payload(analysis.discarded_tile),
            "effective_tile_count": analysis.total_remaining_count,
            "effective_probability": item.effective_probability,
            "expected_fan_per_draw": item.expected_fan_per_draw,
            "conditional_average_fan": item.conditional_average_fan,
            "effective_tiles": [
                {
                    "tile": _tile_to_payload(draw.tile),
                    "remaining_count": draw.remaining_count,
                    "probability": draw.remaining_count / result.wall_remaining_count,
                    "total_fan": draw.evaluation.total_fan,
                    "fans": [FAN_NAMES[fan] for fan in draw.evaluation.fans],
                }
                for draw in analysis.effective_draws
            ],
        }

    def gang_item(item: Any) -> dict[str, Any]:
        analysis = item.analysis
        return {
            "gang": {
                "suit": analysis.candidate.tile.suit.value,
                "rank": analysis.candidate.tile.rank,
                "kind": analysis.candidate.kind,
            },
            "win_probability": item.win_probability,
            "expected_fan_per_draw": item.expected_fan_per_draw,
            "conditional_average_fan": item.conditional_average_fan,
            "winning_remaining_count": sum(
                replacement.remaining_count
                for replacement in analysis.winning_replacements
            ),
        }

    return {
        "wall_remaining_count": result.wall_remaining_count,
        "discard_options": [discard_item(item) for item in result.discard_options],
        "gang_options": [gang_item(item) for item in result.gang_options],
    }


def _tile_from_payload(payload: Mapping[str, Any]) -> Tile:
    try:
        return Tile(Suit(payload["suit"]), int(payload["rank"]))
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("tile must contain suit=tong/tiao and rank=1..9") from error


def _tile_to_payload(tile: Tile | None) -> dict[str, Any] | None:
    if tile is None:
        return None
    return {"suit": tile.suit.value, "rank": tile.rank}


def _meld_from_payload(payload: Mapping[str, Any]) -> Meld:
    try:
        kind = MeldType(payload["kind"])
        tiles = tuple(_tile_from_payload(item) for item in payload["tiles"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("meld must contain kind and tiles") from error
    return Meld(kind, tiles)
