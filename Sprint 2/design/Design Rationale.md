# Design Rationale — Section 4 (Sprint 2)

This document answers the six design-rationale questions from Section 4
of the Sprint 2 design template, using the class diagram in
`Ticket to Ride Class Diagram.drawio` and the implementation in `src/`.

The overall solution direction was: keep a **clean separation between
the rules model and the GUI**, model **each player turn move as an
explicit object** (not a method on `Game`), and put **map data behind a
factory** so the rest of the system stays map-agnostic. Three design
patterns — Factory, Command, Observer — fall out of that direction
naturally and are explained in §5.

---

## 1. Three key classes (not interfaces) and why they are classes, not methods

**`Game` (`src/game.py`).** `Game` is the central controller: it owns
the board, the players, both decks, the face-up area, the scorer and
the observer list, and it drives the turn lifecycle (phase, current
player, draws remaining this turn, final-round trigger). All of that is
*stateful and multi-operation* — `setup()`, `perform_action()`,
`end_turn()`, `consume_draws()`, `_finish_game()` and the observer
notification helpers all read or mutate the same state. Folding it into
a free function would force every operation to take and return that
state explicitly, which is exactly what objects exist to avoid.

**`Player` (`src/player.py`).** Every player is an *instance* with its
own hand, kept tickets, claimed routes, score, colour and remaining
trains, plus methods that mutate that state coherently
(`claim_route()`, `add_cards()`, `remove_cards()`, `add_score()`).
Multiple players exist concurrently and need to be referenced
identifiably (e.g. by `Route.claimed_by`) — that requires object
identity, which methods cannot provide.

**`Scorer` (`src/scorer.py`).** Scoring is logically *one cohesive
responsibility* with several closely related operations: per-route
points, ticket scoring, longest continuous path, longest-path bonus
assignment, and final score computation. Putting these on `Game` would
bloat the controller and mix orchestration with policy. They could
have been a `scoring.py` module of free functions, but making them a
class gives `Game` a single collaborator to consult, lets us inject a
test double during unit tests, and leaves the door open for an
alternative `LondonScorer` subclass with a different point table — a
single seam instead of grepping through loose functions.

## 2. Three key relationships

**`Game` ◆— `Board` (composition, 1).** A `Board` is created by
`LondonMapFactory` inside `Game.__init__` and has the same lifetime as
its `Game`. There is no scenario in which two concurrent games share a
board (each game mutates `Route.claimed_by`). Composition (filled
diamond) communicates exclusive ownership; aggregation would
mis-suggest the board lives outside.

**`Player` ◇— `TrainCard` (aggregation, 0..\*).** A player's hand is an
*aggregation*, not a composition. Train Car cards are not created or
destroyed with the player: they originate in `TrainCardDeck`, move
into the player's hand on a draw, and return to `TrainCardDeck`'s
discard pile when spent on a route. The cards' lifecycle is bound to
the deck/game, not to the player. Composition (which would say
"destroyed with the owner") would be wrong here.

**`Action` ◁— `DrawTrainCardAction` / `ClaimRouteAction` /
`DrawDestinationTicketsAction` (inheritance).** All three turn moves
share the contract `validate(game, player)` then `execute(game,
player)`. Inheritance (the open-triangle arrow) lets `Game.perform_action`
treat any move polymorphically: "validate, then execute, then end the
turn if the move was terminal." This is the Command pattern — see §5.

A fourth relationship worth flagging is `Route` ─ `Player` (`claimed_by`,
**association 0..1**). It is *not* a composition, because both `Route`
and `Player` are owned by `Game` independently — the route just
remembers who claimed it.

## 3. Inheritance — where it is used and why

**Used: `Action` hierarchy.** Three concrete subclasses
(`DrawTrainCardAction`, `ClaimRouteAction`, `DrawDestinationTicketsAction`)
share an identical contract (`validate`/`execute`) and are dispatched
uniformly. Inheritance is the right tool: it gives us substitutability
(the Game treats any subclass identically), enforces the contract via
`@abstractmethod`, and makes adding a new turn action — e.g. a Sprint
3 "use a tunnel" action — a one-class change.

**Deliberately *not* used: `TrainCard`.** A naive design would create a
`LocomotiveCard` subclass of `TrainCard`. We rejected that because the
only behavioural difference between a locomotive and a coloured card is
"is wild during route claiming" — captured by the single check
`card.colour is TrainColor.LOCOMOTIVE`. A subclass would add zero
methods, force every collection that holds train cards to be typed as
the parent class anyway, and would invite Liskov-substitution drift if
locomotives ever needed slightly different state (e.g. when discarded).
Composition over inheritance, plus the rule that inheritance should
add behaviour, not flags, both point at keeping a single `TrainCard`
class with a `TrainColor` field.

**Deliberately *not* used: `Player` subclasses.** A `HumanPlayer` /
`AIPlayer` split is tempting but premature for Sprint 2 (the brief
specifies two humans on one client). With the `Action` abstraction
already in place, Sprint 3 can introduce an AI by writing a class that
*produces* `Action` instances rather than by subclassing `Player`.

## 4. How two specific cardinalities were chosen

**`Game` — `Player` (2..\*).** The rulebook requires at least 2
players, so 1..\* would be wrong. Allowing `*` (zero) is meaningless.
The upper bound for London is 4, so a stricter `2..4` is also
defensible — we used `2..*` because the model code does not bake in a
hard upper bound and we wanted the diagram to reflect what the
implementation actually permits. (A code-level constant, validated in
`Game.__init__`, additionally pins the upper bound for the London
edition.)

**`Route` — `Player` (`claimed_by`, 0..1).** A route starts unclaimed
(0). Once a player claims it, the rule prohibits any other player from
also claiming it in the 2-player London variant; therefore the upper
bound is 1, never 2. A *list* would have suggested shared ownership,
which is not how Ticket to Ride routes work. We chose 0..1 over 1
specifically because the unclaimed state must be representable: many
routes never get claimed in a given game.

A third worth noting is **`FaceUpTrainCardArea` — `TrainCard` (5)**.
Exactly five visible cards by rule — a literal cardinality, not a
range. Slots can transiently be `None` between `take()` and `refill()`,
but the *area itself* always represents five positions; that is what
the cardinality describes.

## 5. Design patterns used and where

**Factory — `LondonMapFactory`.** The London map's cities, routes,
ticket deck and train-card deck are pure data. We hide that data behind
`LondonMapFactory.create_board()`, `create_train_card_deck()`, and
`create_destination_ticket_deck()`. Two benefits: (1) `Game.__init__`
takes a factory parameter and is therefore decoupled from the specific
map, so a Sprint-3 alternative map plugs in by writing a sibling
factory; (2) all the map data lives in exactly one file
(`london_map_factory.py`), making layout edits a single-place change.

**Command — `Action` hierarchy.** Every legal turn move is reified as
an `Action` object encapsulating both *validation* and *effect*. This
gave us:
- A uniform `Game.perform_action(action)` API that the GUI calls.
- A natural place to keep validation right next to the move it
  protects — `ClaimRouteAction.validate` knows about colour matching
  and the "no double-claim between the same two cities" rule, instead
  of scattering those checks across `Game`.
- A clean future path for undo/replay and AI move enumeration: an AI
  can synthesise candidate `Action` instances and call `validate` to
  prune.

**Observer — `GameObserver`.** The model never imports tkinter. Instead,
`Game` keeps an observer list and emits hooks (`on_turn_started`,
`on_route_claimed`, `on_game_over`, etc.). The GUI implements
`GameObserver` and the model stays testable in isolation. `main.py`
already demonstrates this with a `ConsoleObserver`; the tkinter
implementation is the GUI teammate's plug-in point.

## 6. Patterns considered but not used

**Singleton on `Game`.** Tempting because there is logically one game
in flight, but rejected: a singleton makes unit tests painful (state
leaks between tests unless you reset manually), prevents running two
games in the same process (e.g. a "rematch" or "tournament" screen
later), and offers no benefit beyond a global variable, which Python
already provides if anyone really wants it. Plain instantiation in
`main.py` is sufficient.

**State pattern for turn phases.** A full State pattern (with classes
like `BeforeFirstDrawState`, `AfterFirstDrawState`, `EndOfTurnState`)
was considered to model the two-draws-per-turn flow. We rejected it
because the only state-dependent rule we actually need —
"a face-up locomotive cannot be the *second* card drawn" — is captured
by the single integer `Game.draws_remaining_this_turn`. A four-class
state machine for one boolean check is straight ceremony; the rejection
is justified by YAGNI.

**Strategy for player AI.** Considered as a way to swap human vs AI
behaviour (`Player.choose_action(...)` delegating to a strategy). The
brief is explicit that Sprint 2 is two humans on one client, so adding
a strategy now would be speculative generality. Importantly, the
`Action` abstraction *already* makes a Sprint-3 AI a small change:
write something that produces `Action` instances and feed them to
`Game.perform_action`. No retrofit cost.

---

*Reference: class diagram is `Sprint 2/design/Ticket to Ride Class
Diagram.drawio`; corresponding implementation lives under `Sprint
2/src/`.*
