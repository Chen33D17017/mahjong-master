"""Stable, dependency-free types shared by image-recognition adapters."""

from dataclasses import asdict, dataclass
import re
from typing import Any

from ..tiles import Suit, Tile

BBox = tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class TileDetection:
    """One model detection, optionally mapped to this project's tile set."""

    source_label: str
    confidence: float
    bbox: BBox | None = None
    tile: Tile | None = None

    def __post_init__(self) -> None:
        if not self.source_label:
            raise ValueError("source_label must not be empty")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        if self.bbox is not None and len(self.bbox) != 4:
            raise ValueError("bbox must be (x1, y1, x2, y2)")

    @property
    def supported(self) -> bool:
        return self.tile is not None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["tile"] = (
            {"suit": self.tile.suit.value, "rank": self.tile.rank}
            if self.tile is not None
            else None
        )
        return data


@dataclass(frozen=True, slots=True)
class DetectionResult:
    """All raw detections from one image and a small review summary."""

    image_path: str
    detections: tuple[TileDetection, ...]
    model_name: str
    confidence_threshold: float
    image_width: int | None = None
    image_height: int | None = None

    @property
    def supported(self) -> tuple[TileDetection, ...]:
        return tuple(item for item in self.detections if item.supported)

    @property
    def unsupported(self) -> tuple[TileDetection, ...]:
        return tuple(item for item in self.detections if not item.supported)

    def to_dict(self) -> dict[str, Any]:
        from .regions import classify_region, infer_hand_candidate

        hand_candidate = (
            infer_hand_candidate(
                self.detections, self.image_width, self.image_height
            )
            if self.image_width and self.image_height
            else None
        )
        detection_dicts = [item.to_dict() for item in self.detections]
        if self.image_width and self.image_height:
            for item, data in zip(self.detections, detection_dicts, strict=True):
                data["region"] = classify_region(
                    item, self.image_width, self.image_height
                )
        return {
            "image_path": self.image_path,
            "model_name": self.model_name,
            "confidence_threshold": self.confidence_threshold,
            "image_width": self.image_width,
            "image_height": self.image_height,
            "detections": detection_dicts,
            "supported_count": len(self.supported),
            "unsupported_count": len(self.unsupported),
            "inferred_hand_indices": list(hand_candidate.indices)
            if hand_candidate
            else [],
            "inferred_hand_score": hand_candidate.score if hand_candidate else 0.0,
        }


_LABEL_RE = re.compile(r"(?P<family>[a-z]+)[_ -]?(?P<rank>[1-9])$", re.IGNORECASE)
_CHINESE_LABEL_RE = re.compile(r"(?P<rank>[1-9])(?P<suit>筒|條|条)$")


def parse_model_label(label: str) -> Tile | None:
    """Map common model labels to the 18 tiles in Chongzhou Duankagou.

    The model knows more tile families than this variant uses.  Unsupported
    families intentionally return ``None`` so a caller can ask for correction
    rather than inventing a tile.
    """

    normalized = label.strip().lower()
    chinese = _CHINESE_LABEL_RE.fullmatch(normalized)
    if chinese:
        suit = Suit.TONG if chinese.group("suit") == "筒" else Suit.TIAO
        return Tile(suit, int(chinese.group("rank")))

    match = _LABEL_RE.search(normalized)
    if not match:
        return None
    family = match.group("family")
    rank = int(match.group("rank"))
    if family in {"dot", "dots", "circle", "circles", "tong", "筒"}:
        return Tile(Suit.TONG, rank)
    if family in {"bamboo", "bamboos", "stick", "sticks", "tiao", "條", "条"}:
        return Tile(Suit.TIAO, rank)
    return None
