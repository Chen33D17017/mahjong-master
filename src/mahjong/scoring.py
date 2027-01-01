"""Score conversion for the confirmed Chongzhou fan table."""


def discard_score(fan_count: int) -> int:
    """Points paid by the discarder; the confirmed table has no cap."""

    if fan_count < 0:
        raise ValueError("fan count cannot be negative")
    return 2**fan_count


def self_draw_score(fan_count: int) -> int:
    """Points paid by each active opponent on a self-draw."""

    if fan_count <= 0:
        raise ValueError("0-fan self-draw is not allowed")
    return discard_score(fan_count) + 2
