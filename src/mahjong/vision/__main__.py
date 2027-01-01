"""Command line entry point for the first image-recognition slice."""

import argparse
import json
from pathlib import Path

from .mad4mahjong import Mad4MahjongDetector


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect mahjong tiles in an image")
    parser.add_argument("image", type=Path)
    parser.add_argument("--confidence", type=float, default=0.4)
    parser.add_argument("--image-size", type=int, default=1280)
    parser.add_argument("--weights", type=Path)
    args = parser.parse_args()

    detector = Mad4MahjongDetector(args.weights)
    result = detector.detect(
        args.image, confidence=args.confidence, image_size=args.image_size
    )
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
