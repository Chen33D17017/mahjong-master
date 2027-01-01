"""Lazy Mad4Mahjong YOLO adapter.

Importing this module does not require Ultralytics.  The optional dependency is
loaded only when ``Mad4MahjongDetector`` is instantiated, keeping the rules
engine and its test suite lightweight.
"""

from pathlib import Path
from typing import Any

from .types import BBox, DetectionResult, TileDetection, parse_model_label

MODEL_REPO = "mad4mahjong/mad4mahjong-v2-yolo26-nano"
MODEL_FILENAME = "mad4mahjong-v2-yolo26-nano.pt"


class Mad4MahjongDetector:
    """Run the public Mad4Mahjong YOLO26 nano model on a local image."""

    def __init__(self, weights: str | Path | None = None) -> None:
        try:
            from huggingface_hub import hf_hub_download
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "vision dependencies are missing; run `uv sync --extra vision`"
            ) from exc

        weights_path = str(weights) if weights is not None else hf_hub_download(
            MODEL_REPO, MODEL_FILENAME
        )
        self._model = YOLO(weights_path)
        self.model_name = MODEL_REPO

    def detect(
        self,
        image_path: str | Path,
        *,
        confidence: float = 0.4,
        image_size: int = 1280,
    ) -> DetectionResult:
        """Detect tiles and retain unsupported labels for human review."""

        if not 0.0 < confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        path = Path(image_path)
        if not path.is_file():
            raise FileNotFoundError(path)

        result = self._model.predict(
            source=str(path),
            imgsz=image_size,
            conf=confidence,
            device="cpu",
            verbose=False,
        )[0]
        original_shape = getattr(result, "orig_shape", None)
        image_height = int(original_shape[0]) if original_shape else None
        image_width = int(original_shape[1]) if original_shape else None
        obb = getattr(result, "obb", None)
        if obb is None:
            raise RuntimeError("the selected model returned no oriented detections")

        names = result.names
        labels = _tensor_values(obb.cls)
        scores = _tensor_values(obb.conf)
        boxes = _box_values(obb)
        detections: list[TileDetection] = []
        for index, (class_id, score) in enumerate(zip(labels, scores, strict=True)):
            source_label = names[int(class_id)]
            bbox = boxes[index] if index < len(boxes) else None
            detections.append(
                TileDetection(
                    source_label=str(source_label),
                    confidence=float(score),
                    bbox=bbox,
                    tile=parse_model_label(str(source_label)),
                )
            )
        return DetectionResult(
            image_path=str(path),
            detections=tuple(detections),
            model_name=self.model_name,
            confidence_threshold=confidence,
            image_width=image_width,
            image_height=image_height,
        )


def _tensor_values(value: Any) -> list[float]:
    """Convert a torch/numpy scalar sequence without importing either package."""

    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "tolist"):
        value = value.tolist()
    if not isinstance(value, list):
        value = [value]
    return [float(item) for item in value]


def _box_values(obb: Any) -> list[BBox]:
    value = getattr(obb, "xyxy", None)
    if value is None:
        return []
    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "tolist"):
        value = value.tolist()
    return [tuple(float(item) for item in row[:4]) for row in value]
