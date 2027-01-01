from mahjong.tiles import Suit, Tile
from mahjong.vision.regions import classify_region, infer_hand_candidate
from mahjong.vision.types import TileDetection


def detection(rank: int, x: float, y: float) -> TileDetection:
    tile_rank = (rank - 1) % 9 + 1
    return TileDetection(
        f"bamboo_{rank}",
        0.9,
        bbox=(x, y, x + 40, y + 80),
        tile=Tile(Suit.TIAO, tile_rank),
    )


def test_classify_region_uses_four_table_edges() -> None:
    assert classify_region(detection(1, 400, 700), 1000, 1000) == "bottom"
    assert classify_region(detection(1, 400, 50), 1000, 1000) == "top"
    assert classify_region(detection(1, 10, 270), 1000, 1000) == "left"
    assert classify_region(detection(1, 900, 270), 1000, 1000) == "right"


def test_infer_hand_candidate_prefers_bottom_horizontal_row() -> None:
    detections = tuple(
        [detection(rank, 100 + rank * 50, 650 + (rank % 2)) for rank in range(1, 11)]
        + [detection(9, 300, 100), detection(8, 500, 110)]
    )

    candidate = infer_hand_candidate(detections, 1000, 1000)

    assert candidate.indices == tuple(range(10))
    assert candidate.score > 0.7


def test_detection_result_serializes_region_and_candidate() -> None:
    from mahjong.vision.types import DetectionResult

    result = DetectionResult(
        "sample.jpg",
        tuple(detection(rank, 100 + rank * 50, 650) for rank in range(1, 11)),
        "test",
        0.4,
        image_width=1000,
        image_height=1000,
    ).to_dict()

    assert result["inferred_hand_indices"] == list(range(10))
    assert all(item["region"] == "bottom" for item in result["detections"])
