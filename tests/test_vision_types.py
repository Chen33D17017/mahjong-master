from mahjong.tiles import Suit, Tile
from mahjong.vision import DetectionResult, TileDetection, parse_model_label


def test_parse_supported_model_labels() -> None:
    assert parse_model_label("dot_8") == Tile(Suit.TONG, 8)
    assert parse_model_label("bamboo_3") == Tile(Suit.TIAO, 3)
    assert parse_model_label("8筒") == Tile(Suit.TONG, 8)
    assert parse_model_label("3條") == Tile(Suit.TIAO, 3)


def test_parse_unsupported_family_returns_none() -> None:
    assert parse_model_label("character_1") is None
    assert parse_model_label("red_dragon") is None
    assert parse_model_label("flower_1") is None


def test_detection_result_keeps_unsupported_tiles_for_review() -> None:
    supported = TileDetection("dot_8", 0.91, tile=Tile(Suit.TONG, 8))
    unsupported = TileDetection("character_1", 0.88)
    result = DetectionResult(
        "docs/sample.JPG", (supported, unsupported), "test-model", 0.4
    )

    assert result.supported == (supported,)
    assert result.unsupported == (unsupported,)
    assert result.to_dict()["unsupported_count"] == 1
