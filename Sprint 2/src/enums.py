"""Enumerations used across the model layer."""

from enum import Enum, auto


class TrainColor(Enum):
    """Colour of a Train Car card or a Route.

    LOCOMOTIVE is the wild colour; on a Route it represents a "grey" route
    that can be claimed with any single colour.
    """

    PINK = "pink"
    WHITE = "white"
    BLUE = "blue"
    YELLOW = "yellow"
    ORANGE = "orange"
    BLACK = "black"
    RED = "red"
    GREEN = "green"
    LOCOMOTIVE = "locomotive"


class GamePhase(Enum):
    """Top-level game phase used by the Game controller."""

    SETUP = auto()
    PLAYING = auto()
    FINAL_ROUND = auto()
    GAME_OVER = auto()
