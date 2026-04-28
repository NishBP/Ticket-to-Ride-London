"""Decks and the face-up Train Card area."""

from __future__ import annotations

import random
from typing import List, Optional

from .cards import DestinationTicket, TrainCard
from .enums import TrainColor


class TrainCardDeck:
    """Draw pile of Train Car cards with an internal discard pile that
    is automatically reshuffled when the draw pile is exhausted."""

    FACE_UP_SIZE = 5

    def __init__(self, cards: List[TrainCard]) -> None:
        self._draw_pile: List[TrainCard] = list(cards)
        self._discard_pile: List[TrainCard] = []

    def shuffle(self) -> None:
        random.shuffle(self._draw_pile)

    def draw(self) -> Optional[TrainCard]:
        if not self._draw_pile:
            self._reshuffle_discard()
        if not self._draw_pile:
            return None
        return self._draw_pile.pop()

    def discard(self, cards: List[TrainCard]) -> None:
        self._discard_pile.extend(cards)

    def _reshuffle_discard(self) -> None:
        if not self._discard_pile:
            return
        self._draw_pile = list(self._discard_pile)
        self._discard_pile.clear()
        random.shuffle(self._draw_pile)

    @property
    def remaining(self) -> int:
        return len(self._draw_pile) + len(self._discard_pile)


class FaceUpTrainCardArea:
    """The five face-up Train Car cards next to the deck.

    Implements the rulebook's "three locomotives" reshuffle: if at any
    time three of the five face-up cards are locomotives, all five are
    discarded and replaced.
    """

    SIZE = 5
    LOCOMOTIVE_RESHUFFLE_THRESHOLD = 3

    def __init__(self, deck: TrainCardDeck) -> None:
        self._deck = deck
        self._cards: List[Optional[TrainCard]] = [None] * self.SIZE

    @property
    def cards(self) -> List[Optional[TrainCard]]:
        return list(self._cards)

    def refill(self) -> None:
        """Replace any empty slots from the deck and trigger the
        locomotive reshuffle rule until stable."""
        for i in range(self.SIZE):
            if self._cards[i] is None:
                self._cards[i] = self._deck.draw()
        self._enforce_locomotive_rule()

    def take(self, index: int) -> TrainCard:
        if not 0 <= index < self.SIZE:
            raise IndexError(f"Slot {index} out of range.")
        card = self._cards[index]
        if card is None:
            raise ValueError(f"Slot {index} is empty.")
        self._cards[index] = None
        self.refill()
        return card

    def _enforce_locomotive_rule(self) -> None:
        # Rule may chain — keep clearing until below threshold or empty deck.
        while True:
            locos = sum(
                1 for c in self._cards if c is not None and c.is_locomotive
            )
            if locos < self.LOCOMOTIVE_RESHUFFLE_THRESHOLD:
                return
            self._deck.discard([c for c in self._cards if c is not None])
            self._cards = [None] * self.SIZE
            for i in range(self.SIZE):
                self._cards[i] = self._deck.draw()
            if all(c is None for c in self._cards):
                return  # deck exhausted; nothing more we can do


class DestinationTicketDeck:
    """Draw pile of Destination Tickets. Unkept tickets are returned
    to the bottom (FIFO from the bottom)."""

    def __init__(self, tickets: List[DestinationTicket]) -> None:
        self._tickets: List[DestinationTicket] = list(tickets)

    def shuffle(self) -> None:
        random.shuffle(self._tickets)

    def draw(self, count: int) -> List[DestinationTicket]:
        drawn = []
        for _ in range(count):
            if not self._tickets:
                break
            drawn.append(self._tickets.pop())
        return drawn

    def return_to_bottom(self, tickets: List[DestinationTicket]) -> None:
        # The "bottom" is index 0 because draw() pops from the end.
        for t in tickets:
            self._tickets.insert(0, t)

    @property
    def remaining(self) -> int:
        return len(self._tickets)
