"""Blood-battle state transitions."""

from dataclasses import replace

from .game_state import GameState


def mark_player_won(state: GameState, player_index: int) -> GameState:
    """Remove a player from future play after a successful win."""

    if not 0 <= player_index < len(state.players):
        raise ValueError("player index is out of range")
    if state.players[player_index].has_won:
        raise ValueError("player has already won")
    players = list(state.players)
    players[player_index] = replace(players[player_index], has_won=True)
    return replace(state, players=tuple(players))


def blood_battle_finished(state: GameState) -> bool:
    """The hand ends after three wins or when the wall is exhausted."""

    return sum(player.has_won for player in state.players) >= 3 or not state.remaining_wall
