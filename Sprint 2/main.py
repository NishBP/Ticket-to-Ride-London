"""Entry point. Boots a Game with two players using the London map
and prints lifecycle events. The tkinter GUI is wired up by
teammates: it just registers a `GameObserver` against this `Game`
and dispatches user input as `Action` instances."""

from __future__ import annotations

from src.game import STARTING_TRAINS, Game
from src.game_observer import GameObserver
from src.player import Player


class ConsoleObserver(GameObserver):
    def on_game_started(self) -> None:
        print("[event] game started")

    def on_setup_complete(self) -> None:
        print("[event] setup complete")

    def on_turn_started(self, player) -> None:
        print(f"[event] turn started: {player.name}")

    def on_turn_ended(self, player) -> None:
        print(f"[event] turn ended:   {player.name}")

    def on_train_card_drawn(self, player, card, from_face_up) -> None:
        src = "face-up" if from_face_up else "deck"
        print(f"[event] {player.name} drew {card} from {src}")

    def on_route_claimed(self, player, route) -> None:
        print(f"[event] {player.name} claimed {route}")

    def on_destination_tickets_drawn(self, player, kept) -> None:
        print(f"[event] {player.name} kept tickets: {kept}")

    def on_final_round_started(self, last_player) -> None:
        print(f"[event] final round triggered by {last_player.name}")

    def on_game_over(self, winner, scores) -> None:
        print(f"[event] game over. winner: {winner.name}")
        for p, s in scores.items():
            print(f"  {p.name}: {s}")


def main() -> None:
    p1 = Player("Alice", "red", STARTING_TRAINS)
    p2 = Player("Bob", "blue", STARTING_TRAINS)
    game = Game([p1, p2])
    game.add_observer(ConsoleObserver())
    game.setup()
    print(f"Phase after setup: {game.phase}")
    print(f"Current player:    {game.current_player.name}")
    print(f"Hand size:         {len(game.current_player.hand)}")
    print(f"Tickets:           {len(game.current_player.tickets)}")


if __name__ == "__main__":
    main()
