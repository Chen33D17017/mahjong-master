from mahjong.tiles import Suit, Tile, TILE_KIND_COUNT, counts_from_tiles, full_wall, tile_from_id


def test_full_wall_has_72_tiles_and_18_kinds() -> None:
    wall = full_wall()
    assert len(wall) == 72
    assert len(set(wall)) == TILE_KIND_COUNT
    assert all(wall.count(tile) == 4 for tile in set(wall))


def test_tile_id_round_trip() -> None:
    for suit in Suit:
        for rank in range(1, 10):
            tile = Tile(suit, rank)
            assert tile_from_id(tile.tile_id) == tile


def test_counts_reject_more_than_four_copies() -> None:
    tile = Tile(Suit.TONG, 1)
    try:
        counts_from_tiles([tile] * 5)
    except ValueError:
        pass
    else:
        raise AssertionError("five copies of a tile must be rejected")
