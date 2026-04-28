# Ticket to Ride - London (Sprint 2)

Python implementation of the Ticket to Ride board game using the London map.
Sprint 2 deliverable corresponding to Task 1 of the brief: a complete class
diagram and the matching object-oriented Python implementation.

## Layout

```
Sprint 2/
├── README.md
├── main.py                       # Entry point (boots a Game instance)
└── src/
    ├── enums.py                  # TrainColor, GamePhase
    ├── board.py                  # Board, City, Route
    ├── cards.py                  # TrainCard, DestinationTicket
    ├── decks.py                  # TrainCardDeck, DestinationTicketDeck,
    │                             #   FaceUpTrainCardArea
    ├── player.py                 # Player
    ├── actions.py                # Action (abstract) + 3 concrete actions
    │                             #   (Command pattern)
    ├── scorer.py                 # Scorer (longest path + final scoring)
    ├── game_observer.py          # GameObserver (Observer pattern)
    ├── london_map_factory.py     # LondonMapFactory (Factory pattern)
    └── game.py                   # Game (main controller)
```

## Coverage of brief Section 2.1

| Requirement                  | Where it lives                                     |
| ---------------------------- | -------------------------------------------------- |
| (i) Initial game state       | `Game.setup()`, `LondonMapFactory`                 |
| (ii) Drawing Train Car cards | `actions.DrawTrainCardAction`                      |
| (iii) Claiming a route       | `actions.ClaimRouteAction`                         |
| (iv) Drawing Destination Tickets | `actions.DrawDestinationTicketsAction`         |
| (v) Ending and winning       | `Game.end_turn()`, `Scorer.compute_final_scores()` |

## Running

```
python3 main.py
```

A tkinter GUI is the responsibility of the rest of the team for Sprint 2;
this submodule provides the OO model layer the GUI plugs into via
`GameObserver`.
