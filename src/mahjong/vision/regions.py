"""Geometry-only guesses about where detected tiles are on a table photo."""

from dataclasses import dataclass
from statistics import mean

from .types import TileDetection


REGIONS = ("top", "right", "bottom", "left", "table", "unknown")


@dataclass(frozen=True, slots=True)
class HandCandidate:
    """A ranked candidate row; the user still has to confirm it."""

    indices: tuple[int, ...]
    score: float


def center(item: TileDetection) -> tuple[float, float] | None:
    if item.bbox is None:
        return None
    x1, y1, x2, y2 = item.bbox
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def classify_region(item: TileDetection, width: int, height: int) -> str:
    """Classify a detection by the nearest broad table edge.

    The bottom region gets a slightly wider band because the first supported
    camera setup places the player's hand near the lower half of the image.
    This is only a UI hint, never a rules-engine decision.
    """

    point = center(item)
    if point is None or width <= 0 or height <= 0:
        return "unknown"
    x, y = point
    if y >= height * 0.32:
        return "bottom"
    if y <= height * 0.30:
        return "top"
    if x <= width * 0.25:
        return "left"
    if x >= width * 0.75:
        return "right"
    return "table"


def infer_hand_candidate(
    detections: tuple[TileDetection, ...], width: int, height: int
) -> HandCandidate:
    """Find the strongest horizontal row in the bottom region.

    The score combines bottom position, row alignment, and a plausible hand
    size. It is deliberately explainable and conservative: no candidate means
    no automatic preselection in the UI.
    """

    candidates = [
        (index, center(item))
        for index, item in enumerate(detections)
        if item.supported and classify_region(item, width, height) == "bottom"
    ]
    candidates = [(index, point) for index, point in candidates if point is not None]
    if not candidates:
        return HandCandidate((), 0.0)

    heights = [
        item.bbox[3] - item.bbox[1]
        for item in detections
        if item.supported and item.bbox is not None
    ]
    typical_height = max(mean(heights) if heights else height * 0.08, 1.0)
    rows: list[list[tuple[int, tuple[float, float]]]] = []
    for index, point in sorted(candidates, key=lambda pair: pair[1][1]):
        for row in rows:
            row_y = mean(item[1][1] for item in row)
            if abs(point[1] - row_y) <= typical_height * 0.75:
                row.append((index, point))
                break
        else:
            rows.append([(index, point)])

    def score(row: list[tuple[int, tuple[float, float]]]) -> float:
        y_values = [point[1] for _, point in row]
        average_y = mean(y_values)
        deviation = mean(abs(value - average_y) for value in y_values)
        alignment = max(0.0, 1.0 - deviation / typical_height)
        count = len(row)
        count_score = 1.0 if 10 <= count <= 14 else 0.6 if 8 <= count <= 15 else 0.2
        bottomness = min(1.0, average_y / height)
        return 0.45 * bottomness + 0.35 * alignment + 0.20 * count_score

    best = max(rows, key=score)
    return HandCandidate(
        indices=tuple(index for index, _ in sorted(best, key=lambda pair: pair[1][0])),
        score=round(score(best), 4),
    )
