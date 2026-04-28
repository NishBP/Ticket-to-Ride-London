"""Card value objects: TrainCard and DestinationTicket."""

from __future__ import annotations

from .board import City
from .enums import TrainColor


class TrainCard:
    """A single Train Car card. A Locomotive is a TrainCard with
    colour == TrainColor.LOCOMOTIVE; it is treated as a wild card during
    route claiming. Modelling locomotives as a colour rather than a
    subclass keeps the deck homogeneous and avoids unnecessary
    inheritance (see design rationale §3)."""

    def __init__(self, colour: TrainColor) -> None:
        self._colour = colour

    @property
    def colour(self) -> TrainColor:
        return self._colour

    @property
    def is_locomotive(self) -> bool:
        return self._colour is TrainColor.LOCOMOTIVE

    def __repr__(self) -> str:
        return f"TrainCard({self._colour.value})"


class DestinationTicket:
    """An objective card connecting two cities for a given point value."""

    def __init__(self, start_city: City, end_city: City, point_value: int) -> None:
        self._start_city = start_city
        self._end_city = end_city
        self._point_value = point_value

    @property
    def start_city(self) -> City:
        return self._start_city

    @property
    def end_city(self) -> City:
        return self._end_city

    @property
    def point_value(self) -> int:
        return self._point_value

    def __repr__(self) -> str:
        return (
            f"DestinationTicket({self._start_city.name}->"
            f"{self._end_city.name}, {self._point_value}pts)"
        )
