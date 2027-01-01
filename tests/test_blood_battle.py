from mahjong.blood_battle import blood_battle_finished, mark_player_won
from mahjong.game_state import GameState, PlayerState
from mahjong.hands import Hand
from mahjong.tiles import full_wall


def state(winners: tuple[int, ...] = (), wall_size: int = 10) -> GameState:
    empty = Hand.from_tiles([])
    players = tuple(PlayerState(empty, has_won=index in winners) for index in range(4))
    return GameState(players, full_wall()[:wall_size], dealer=0, current_player=0)


def test_mark_player_won_removes_player_from_active_indexes() -> None:
    updated = mark_player_won(state(), 2)
    assert updated.players[2].has_won
    assert updated.active_player_indexes == (0, 1, 3)


def test_blood_battle_ends_after_three_wins_or_empty_wall() -> None:
    assert blood_battle_finished(state((0, 1, 2)))
    assert blood_battle_finished(state(wall_size=0))
    assert not blood_battle_finished(state((0, 1)))
