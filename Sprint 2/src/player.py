"""Player aggregate."""

from __future__ import annotations

from collections import Counter
from typing import Dict, List

from .cards import DestinationTicket, TrainCard
from .enums import TrainColor


class Player:
    """A participant in the game.

    Holds the player's hand of Train Car cards, their kept Destination
    Tickets, claimed routes, score, and remaining train pieces. Methods
    here are state mutators called by `Action` objects, not by the GUI
    directly — see `actions.py`.
    """

    def __init__(self, name: str, colour: str, starting_trains: int) -> None:
        self._name = name
        self._colour = colour  # display colour for the player's pieces
        self._score = 0
        self._remaining_trains = starting_trains
        self._hand: List[TrainCard] = []
        self._tickets: List[DestinationTicket] = []
        self._claimed_routes: List["Route"] = []  # type: ignore[name-defined]

    # -- read-only views ------------------------------------------------

    @property
    def name(self) -> str:
        return self._name

    @property
    def colour(self) -> str:
        return self._colour

    @property
    def score(self) -> int:
        return self._score

    @property
    def remaining_trains(self) -> int:
        return self._remaining_trains

    @property
    def hand(self) -> List[TrainCard]:
        return list(self._hand)

    @property
    def tickets(self) -> List[DestinationTicket]:
        return list(self._tickets)

    @property
    def claimed_routes(self) -> List["Route"]:  # type: ignore[name-defined]
        return list(self._claimed_routes)

    # -- mutators -------------------------------------------------------

    def add_card(self, card: TrainCard) -> None:
        self._hand.append(card)

    def add_cards(self, cards: List[TrainCard]) -> None:
        self._hand.extend(cards)

    def remove_cards(self, cards: List[TrainCard]) -> None:
        for c in cards:
            self._hand.remove(c)

    def add_ticket(self, ticket: DestinationTicket) -> None:
        self._tickets.append(ticket)

    def add_tickets(self, tickets: List[DestinationTicket]) -> None:
        self._tickets.extend(tickets)

    def claim_route(self, route: "Route") -> None:  # type: ignore[name-defined]
        if self._remaining_trains < route.length:
            raise ValueError("Not enough trains to claim this route.")
        self._claimed_routes.append(route)
        self._remaining_trains -= route.length
        route.claim(self)

    def add_score(self, points: int) -> None:
        self._score += points

    # -- queries used by ClaimRouteAction validation --------------------

    def hand_by_colour(self) -> Dict[TrainColor, int]:
        return Counter(c.colour for c in self._hand)

    def has_already_claimed_between(self, a, b) -> bool:
        """Per assumption from Sprint 1: a player may not claim two
        routes that share the same pair of endpoint cities."""
        return any(r.connects(a, b) for r in self._claimed_routes)

    def __repr__(self) -> str:
        return f"Player({self._name!r}, {self._colour})"
