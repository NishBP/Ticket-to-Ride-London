"""Player turn actions implemented as the Command pattern.

Each Action encapsulates one of the three things a player can do on
their turn: draw Train Car cards, claim a Route, or draw Destination
Tickets. Each subclass implements `validate()` and `execute()`. The
Game controller calls `validate()` before `execute()` so illegal moves
never mutate state."""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional, TYPE_CHECKING
from .cards import DestinationTicket, TrainCard
from .enums import TrainColor

if TYPE_CHECKING:
    from .board import Route
    from .game import Game
    from .player import Player


class Action(ABC):
    """Abstract base class for a single turn action."""

    @abstractmethod
    def validate(self, game: "Game", player: "Player") -> None:
        """Raise ValueError if the action is illegal."""

    @abstractmethod
    def execute(self, game: "Game", player: "Player") -> None:
        """Apply the action's effects. Caller has already validated."""


# --------------------------------------------------------------------- #
# Draw Train Car cards
# --------------------------------------------------------------------- #

class DrawTrainCardAction(Action):
    """Draw one Train Car card from either the deck (None) or the
    face-up area (slot index 0..4).

    A turn consists of two such actions, except when the first card
    drawn is a face-up locomotive — in that case a second draw is not
    permitted. The Game controller manages the two-draws-per-turn
    sequencing; this Action validates a single draw."""

    def __init__(self, face_up_index: Optional[int] = None) -> None:
        self._face_up_index = face_up_index
        self._drawn: Optional[TrainCard] = None

    @property
    def drawn(self) -> Optional[TrainCard]:
        return self._drawn

    @property
    def is_face_up(self) -> bool:
        return self._face_up_index is not None

    def validate(self, game: "Game", player: "Player") -> None:
        if self.is_face_up:
            slot = game.face_up_area.cards[self._face_up_index]  # type: ignore[index]
            if slot is None:
                raise ValueError("Selected face-up slot is empty.")
            # If this is the second draw of the turn, locomotives are
            # disallowed from the face-up area.
            if game.draws_remaining_this_turn == 1 and slot.is_locomotive:
                raise ValueError(
                    "Cannot take a face-up locomotive as second draw."
                )
        else:
            if game.train_card_deck.remaining == 0:
                raise ValueError("Train Card deck is empty.")

    def execute(self, game: "Game", player: "Player") -> None:
        if self.is_face_up:
            card = game.face_up_area.take(self._face_up_index)  # type: ignore[arg-type]
        else:
            card = game.train_card_deck.draw()
            assert card is not None  # guarded by validate()
        player.add_card(card)
        self._drawn = card
        # A face-up locomotive consumes the entire turn (counts as two).
        if self.is_face_up and card.is_locomotive:
            game.consume_draws(2)
        else:
            game.consume_draws(1)
        game.notify_train_card_drawn(player, card, self.is_face_up)


# --------------------------------------------------------------------- #
# Claim a Route
# --------------------------------------------------------------------- #

class ClaimRouteAction(Action):
    """Claim an unclaimed route by paying matching coloured cards.

    `cards_to_spend` must contain exactly `route.length` cards from the
    player's hand whose colours satisfy the route. For a coloured
    route, every spent card must be either the route's colour or a
    locomotive. For a grey route (TrainColor.LOCOMOTIVE), every spent
    card must share a single colour (locomotives still wild)."""

    def __init__(self, route: "Route", cards_to_spend: List[TrainCard]) -> None:
        self._route = route
        self._cards = list(cards_to_spend)

    @property
    def route(self) -> "Route":
        return self._route

    def validate(self, game: "Game", player: "Player") -> None:
        if self._route.is_claimed:
            raise ValueError("Route is already claimed.")
        if player.has_already_claimed_between(
            self._route.start_city, self._route.end_city
        ):
            raise ValueError(
                "You already own a route between these two cities."
            )
        if game.draws_remaining_this_turn < 2:
            raise ValueError("Cannot claim a route after drawing a train card.")
        if len(self._cards) != self._route.length:
            raise ValueError(
                f"Route requires exactly {self._route.length} cards."
            )
        if player.remaining_trains < self._route.length:
            raise ValueError("Not enough train pieces remaining.")
        # All paid cards must be in hand.
        hand = list(player.hand)
        for c in self._cards:
            if c not in hand:
                raise ValueError("Tried to spend a card not in hand.")
            hand.remove(c)
        # Colour rule.
        non_loco = [c for c in self._cards if not c.is_locomotive]
        colours = {c.colour for c in non_loco}
        if self._route.colour is TrainColor.LOCOMOTIVE:
            # Grey route: any one colour is fine.
            if len(colours) > 1:
                raise ValueError(
                    "Grey route must be paid with a single colour."
                )
        else:
            if any(c is not self._route.colour for c in colours):
                raise ValueError(
                    f"Coloured route requires "
                    f"{self._route.colour.value} or locomotive cards."
                )

    def execute(self, game: "Game", player: "Player") -> None:
        player.remove_cards(self._cards)
        game.train_card_deck.discard(self._cards)
        player.claim_route(self._route)
        # Score the route immediately by length.
        player.add_score(game.scorer.points_for_route_length(self._route.length))
        game.consume_draws(game.draws_remaining_this_turn)  # ends draws
        game.notify_route_claimed(player, self._route)


# --------------------------------------------------------------------- #
# Draw Destination Tickets
# --------------------------------------------------------------------- #

class DrawDestinationTicketsAction(Action):
    """Draw 3 Destination Tickets, keep at least `min_keep` (default 1
    during normal play, 2 during initial setup), return the rest to
    the bottom of the deck."""

    DRAW_COUNT = 3

    def __init__(
        self,
        kept_indices: List[int],
        min_keep: int = 1,
    ) -> None:
        self._kept_indices = list(kept_indices)
        self._min_keep = min_keep
        self._offered: List[DestinationTicket] = []
        self._kept: List[DestinationTicket] = []

    @property
    def offered(self) -> List[DestinationTicket]:
        return list(self._offered)

    @property
    def kept(self) -> List[DestinationTicket]:
        return list(self._kept)

    def validate(self, game: "Game", player: "Player") -> None:
        if (
            game.destination_ticket_deck.remaining == 0
            and game._pending_destination_offer is None
        ):
            raise ValueError("Destination Ticket deck is empty.")
        if game.draws_remaining_this_turn < 2:
            raise ValueError("Cannot draw destination tickets after drawing a train card.")
        if not (0 < len(self._kept_indices) <= self.DRAW_COUNT):
            raise ValueError(
                f"Must keep between 1 and {self.DRAW_COUNT} tickets."
            )
        if len(self._kept_indices) < self._min_keep:
            raise ValueError(
                f"Must keep at least {self._min_keep} tickets."
            )
        if len(set(self._kept_indices)) != len(self._kept_indices):
            raise ValueError("Duplicate kept indices.")

    def execute(self, game: "Game", player: "Player") -> None:
        ##offered = game.destination_ticket_deck.draw(self.DRAW_COUNT)
        offered = game.consume_destination_offer()
        self._offered = offered
        kept = [offered[i] for i in self._kept_indices if i < len(offered)]
        returned = [t for t in offered if t not in kept]
        self._kept = kept
        player.add_tickets(kept)
        game.destination_ticket_deck.return_to_bottom(returned)
        game.consume_draws(game.draws_remaining_this_turn)  # ends draws
        game.notify_destination_tickets_drawn(player, kept)
