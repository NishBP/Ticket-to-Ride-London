"""Game controller. Owns all model collaborators and drives the turn
loop. The GUI talks to a Game instance through `perform_action()` and
listens for state changes via `GameObserver`."""

from __future__ import annotations
from typing import Dict, List, Optional
from .actions import (
    Action,
    DrawDestinationTicketsAction,
    DrawTrainCardAction,
)
from .board import Board
from .cards import DestinationTicket
from .decks import (
    DestinationTicketDeck,
    FaceUpTrainCardArea,
    TrainCardDeck,
)
from .enums import GamePhase
from .game_observer import GameObserver
from .london_map_factory import LondonMapFactory
from .player import Player
from .scorer import Scorer


# London edition: smaller play area, fewer trains.
# 17 trains in the London version of the game!
STARTING_TRAINS = 17
INITIAL_TRAIN_CARD_HAND = 4
INITIAL_TICKET_OFFER = 3
INITIAL_TICKET_MIN_KEEP = 2
DRAWS_PER_TURN = 2
END_GAME_TRAIN_THRESHOLD = 2


class Game:
    """Coordinates Board, decks, players and the turn lifecycle."""

    def __init__(
        self,
        players: List[Player],
        factory: Optional[LondonMapFactory] = None,
    ) -> None:
        if not 2 <= len(players) <= 4:
            raise ValueError("Ticket to Ride supports 2-4 players.")
        self._players = players
        self._factory = factory or LondonMapFactory()
        self._board: Board = self._factory.create_board()
        self._train_card_deck: TrainCardDeck = (
            self._factory.create_train_card_deck()
        )
        self._destination_ticket_deck: DestinationTicketDeck = (
            self._factory.create_destination_ticket_deck(self._board)
        )
        self._face_up_area = FaceUpTrainCardArea(self._train_card_deck)
        self._scorer = Scorer()
        self._observers: List[GameObserver] = []
        self._phase = GamePhase.SETUP
        self._current_index = 0
        self._draws_remaining_this_turn = DRAWS_PER_TURN
        self._final_round_trigger: Optional[Player] = None
        self._pending_destination_offer: Optional[List["DestinationTicket"]] = None ###

    # -- collaborators (read-only) -------------------------------------

    @property
    def board(self) -> Board:
        return self._board

    @property
    def players(self) -> List[Player]:
        return list(self._players)

    @property
    def train_card_deck(self) -> TrainCardDeck:
        return self._train_card_deck

    @property
    def destination_ticket_deck(self) -> DestinationTicketDeck:
        return self._destination_ticket_deck

    @property
    def face_up_area(self) -> FaceUpTrainCardArea:
        return self._face_up_area

    @property
    def scorer(self) -> Scorer:
        return self._scorer

    @property
    def phase(self) -> GamePhase:
        return self._phase

    @property
    def current_player(self) -> Player:
        return self._players[self._current_index]

    @property
    def draws_remaining_this_turn(self) -> int:
        return self._draws_remaining_this_turn

    # -- observer plumbing --------------------------------------------

    def add_observer(self, observer: GameObserver) -> None:
        self._observers.append(observer)

    def notify_train_card_drawn(self, player, card, from_face_up) -> None:
        for o in self._observers:
            o.on_train_card_drawn(player, card, from_face_up)

    def notify_route_claimed(self, player, route) -> None:
        for o in self._observers:
            o.on_route_claimed(player, route)

    def notify_destination_tickets_drawn(self, player, kept) -> None:
        for o in self._observers:
            o.on_destination_tickets_drawn(player, kept)

    # -- setup --------------------------------------------------------

    def setup(self) -> None:
        """Perform the initial deal: face-up area, starting hands and
        each player's first 3 destination tickets (keep at least 2)."""
        if self._phase is not GamePhase.SETUP:
            raise RuntimeError("setup() may only be called once.")
        for o in self._observers:
            o.on_game_started()

        self._face_up_area.refill()

        for p in self._players:
            for _ in range(INITIAL_TRAIN_CARD_HAND):
                card = self._train_card_deck.draw()
                if card is not None:
                    p.add_card(card)
            offered = self._destination_ticket_deck.draw(INITIAL_TICKET_OFFER)
            # In a real GUI flow each player chooses; here we keep all
            # three by default and let a teammate's GUI override by
            # exposing a hook. The rule is "keep at least 2".
            p.add_tickets(offered)

        self._phase = GamePhase.PLAYING
        self._draws_remaining_this_turn = DRAWS_PER_TURN
        for o in self._observers:
            o.on_setup_complete()
            o.on_turn_started(self.current_player)

    # -- turn loop ----------------------------------------------------

    def perform_action(self, action: Action) -> None:
        """Validate then execute a single action for the current
        player, advancing to the next turn when the action sequence
        completes."""
        if self._phase not in (GamePhase.PLAYING, GamePhase.FINAL_ROUND):
            raise RuntimeError(f"Cannot act in phase {self._phase}.")
        action.validate(self, self.current_player)
        action.execute(self, self.current_player)
        # A claim-route or draw-tickets action ends the turn outright.
        # A draw-train-card action ends the turn after two draws.
        if not isinstance(action, DrawTrainCardAction):
            self.end_turn()
        elif self._draws_remaining_this_turn <= 0:
            self.end_turn()

    def consume_draws(self, n: int) -> None:
        self._draws_remaining_this_turn = max(
            0, self._draws_remaining_this_turn - n
        )

    ###
    ###

    def peek_destination_offer(self) -> List["DestinationTicket"]:
        if self._pending_destination_offer is None:
            self._pending_destination_offer = self._destination_ticket_deck.draw(
                DrawDestinationTicketsAction.DRAW_COUNT
            )
        return list(self._pending_destination_offer)

    def consume_destination_offer(self) -> List["DestinationTicket"]:
        if self._pending_destination_offer is not None:
            offered = self._pending_destination_offer
            self._pending_destination_offer = None
            return offered
        return self._destination_ticket_deck.draw(
            DrawDestinationTicketsAction.DRAW_COUNT
        )

    ###
    
    def end_turn(self) -> None:
        finished_player = self.current_player
        for o in self._observers:
            o.on_turn_ended(finished_player)

        # End-game trigger: ≤ 2 trains left at end of turn.
        if (
            self._phase is GamePhase.PLAYING
            and finished_player.remaining_trains <= END_GAME_TRAIN_THRESHOLD
        ):
            self._phase = GamePhase.FINAL_ROUND
            self._final_round_trigger = finished_player
            for o in self._observers:
                o.on_final_round_started(finished_player)

        self._advance_to_next_player()

        # If we're back to the trigger after FINAL_ROUND, finish the game.
        if (
            self._phase is GamePhase.FINAL_ROUND
            and self._final_round_trigger is not None
            and self.current_player is self._final_round_trigger
        ):
            self._finish_game()
            return

        self._draws_remaining_this_turn = DRAWS_PER_TURN
        for o in self._observers:
            o.on_turn_started(self.current_player)

    def _advance_to_next_player(self) -> None:
        self._current_index = (self._current_index + 1) % len(self._players)

    # -- game end -----------------------------------------------------

    def _finish_game(self) -> None:
        self._phase = GamePhase.GAME_OVER
        scores = self._scorer.compute_final_scores(self._players, self._board)
        winner = self._determine_winner(scores)
        for o in self._observers:
            o.on_game_over(winner, dict(scores))

    def _determine_winner(
        self, scores: Dict[Player, int]
    ) -> Player:
        """Standard tie-breaking: highest score; if tied, most
        completed destination tickets; if still tied, longest path."""
        ordered = sorted(
            self._players,
            key=lambda p: (
                scores[p],
                len(self._scorer.score_tickets(p, self._board)[1]),
                self._scorer.longest_continuous_path(p),
            ),
            reverse=True,
        )
        return ordered[0]
