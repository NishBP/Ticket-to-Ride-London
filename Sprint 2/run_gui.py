"""GUI entry point — launch Ticket to Ride: London with the tkinter
interface.  Run from the 'Sprint 2' directory:

    python run_gui.py
"""

from src.game import Game, STARTING_TRAINS
from src.player import Player
from src.tk_gui import TkGui


def main() -> None:
    players = [
        Player("Player 1", "red", STARTING_TRAINS),
        Player("Player 2", "blue", STARTING_TRAINS),
    ]
    game = Game(players)
    gui = TkGui(game)
    game.setup()
    gui.run()


if __name__ == "__main__":
    main()
