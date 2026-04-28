"""Observer interface used to decouple the model from the tkinter view.

The GUI implements this interface and registers itself with the Game.
The model never imports tkinter — the only coupling is via these
hooks. See design rationale §5 (Observer pattern)."""

from __future__ import annotations

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .cards import DestinationTicket, TrainCard
    from .player import Player


class GameObserver:
    """Hooks invoked by the Game when notable state changes occur.

    Implementations may override only the events they care about; all
    methods default to no-ops.
    """

    def on_game_started(self) -> None:
        ...

    def on_setup_complete(self) -> None:
        ...

    def on_turn_started(self, player: "Player") -> None:
        ...

    def on_turn_ended(self, player: "Player") -> None:
        ...

    def on_train_card_drawn(
        self, player: "Player", card: "TrainCard", from_face_up: bool
    ) -> None:
        ...

    def on_route_claimed(self, player: "Player", route) -> None:
        ...

    def on_destination_tickets_drawn(
        self, player: "Player", kept: List["DestinationTicket"]
    ) -> None:
        ...

    def on_final_round_started(self, last_player: "Player") -> None:
        ...

    def on_game_over(self, winner: "Player", scores: dict) -> None:
        ...
