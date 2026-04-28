"""Board, City and Route — the static map state."""

from __future__ import annotations

from typing import List, Optional, Tuple

from .enums import TrainColor


class City:
    """A node on the London map."""

    def __init__(self, name: str, position: Tuple[int, int] = (0, 0)) -> None:
        self._name = name
        self._position = position

    @property
    def name(self) -> str:
        return self._name

    @property
    def position(self) -> Tuple[int, int]:
        return self._position

    def __repr__(self) -> str:
        return f"City({self._name!r})"

    def __hash__(self) -> int:
        return hash(self._name)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, City) and self._name == other._name


class Route:
    """A coloured edge of fixed length between two cities."""

    def __init__(
        self,
        start_city: City,
        end_city: City,
        length: int,
        colour: TrainColor,
    ) -> None:
        self._start_city = start_city
        self._end_city = end_city
        self._length = length
        self._colour = colour
        self._claimed_by: Optional["Player"] = None  # type: ignore[name-defined]

    @property
    def start_city(self) -> City:
        return self._start_city

    @property
    def end_city(self) -> City:
        return self._end_city

    @property
    def length(self) -> int:
        return self._length

    @property
    def colour(self) -> TrainColor:
        return self._colour

    @property
    def is_claimed(self) -> bool:
        return self._claimed_by is not None

    @property
    def claimed_by(self):
        return self._claimed_by

    def claim(self, player) -> None:
        if self.is_claimed:
            raise ValueError(f"Route {self} already claimed.")
        self._claimed_by = player

    def connects(self, a: City, b: City) -> bool:
        return {a, b} == {self._start_city, self._end_city}

    def other_endpoint(self, city: City) -> City:
        if city == self._start_city:
            return self._end_city
        if city == self._end_city:
            return self._start_city
        raise ValueError(f"{city} is not an endpoint of {self}.")

    def __repr__(self) -> str:
        return (
            f"Route({self._start_city.name}-{self._end_city.name}, "
            f"len={self._length}, {self._colour.value})"
        )


class Board:
    """Container for the cities and routes that make up the map."""

    def __init__(self, cities: List[City], routes: List[Route]) -> None:
        self._cities = list(cities)
        self._routes = list(routes)

    @property
    def cities(self) -> List[City]:
        return list(self._cities)

    @property
    def routes(self) -> List[Route]:
        return list(self._routes)

    def get_city(self, name: str) -> City:
        for c in self._cities:
            if c.name == name:
                return c
        raise KeyError(f"No city named {name!r} on the board.")

    def routes_between(self, a: City, b: City) -> List[Route]:
        return [r for r in self._routes if r.connects(a, b)]

    def routes_owned_by(self, player) -> List[Route]:
        return [r for r in self._routes if r.claimed_by is player]
