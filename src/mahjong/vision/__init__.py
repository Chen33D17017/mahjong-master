"""Image-recognition adapters for turning photos into tile detections.

The vision package deliberately stops at a reviewable list of detections.  It
does not decide which detections belong to the player's hand or silently build
a valid :class:`~mahjong.snapshot.BoardSnapshot`.
"""

from .types import DetectionResult, TileDetection, parse_model_label

__all__ = ["DetectionResult", "TileDetection", "parse_model_label"]
