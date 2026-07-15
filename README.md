# Ticket to Ride — London

A digital implementation of the board game **Ticket to Ride (London map)**, built in
Python as the semester-long team project for **FIT3077 – Software Engineering:
Architecture and Design** at **Monash University** (Semester 1, 2026).

The project was delivered by **Team 13 — "The Trainiacs"** across three sprints,
progressing from domain modelling and prototypes to a fully playable,
object-oriented game with a tkinter GUI.

---

## 📌 About this repository

> **This was an academic group assignment.** All development originally happened in a
> **private Monash GitLab repository** that is only accessible to Monash staff and
> enrolled students. This repository is a transfer of that work to GitHub for **public
> visibility / portfolio purposes**.
>
> The full Git **commit history and original author attribution have been preserved** in
> this transfer. However, GitLab-native collaboration data — merge requests, issues, CI
> pipelines, and the GitLab contribution graph — **could not be carried across**, as those
> live outside the Git history itself. Committed build artifacts (PyInstaller `build/` and
> `dist/` output, `.exe`/`.pyz` binaries, and `.DS_Store` files) were stripped from the
> history to keep this public copy clean.

## 🎮 The game

Ticket to Ride is a route-building game. Players collect coloured train-car cards,
claim routes between cities on the London map, and complete secret destination
tickets to score points. This implementation covers the core loop: game setup,
drawing train-car cards, claiming routes, drawing destination tickets, and end-game
scoring (including the longest-continuous-path bonus).

## 🗂️ Repository structure

```
.
├── Sprint 1/                 # Design & prototyping
│   ├── Diagram Raw files/    #   UML class diagram + dynamic (sequence) models (.drawio)
│   ├── Diagram Exported files/ # PDF exports of the above
│   └── prototypes/           #   Individual technical prototypes (one per team member)
│
├── Sprint 2/                 # Object-oriented implementation
│   ├── main.py               #   Console entry point (headless game + event log)
│   ├── run_gui.py            #   tkinter GUI entry point
│   ├── src/                  #   Game model layer (see below)
│   └── design/               #   Class diagram + design rationale
│
├── docs/                     # Sprint design documents (PDF)
│   ├── Sprint 1.pdf
│   ├── Sprint 2.pdf
│   └── Sprint 3.pdf
│
└── README.md
```

### Core model (`Sprint 2/src/`)

| Module                   | Responsibility                                              |
| ------------------------ | ---------------------------------------------------------- |
| `game.py`                | Main game controller / turn loop                           |
| `board.py`               | `Board`, `City`, `Route`                                   |
| `cards.py`, `decks.py`   | Train-car cards, destination tickets, and their decks      |
| `player.py`              | Player state (hand, trains, claimed routes)                |
| `actions.py`             | Player actions as **Command**-pattern objects              |
| `scorer.py`              | Final scoring + longest-path calculation                   |
| `game_observer.py`       | **Observer** pattern for decoupling the GUI from the model |
| `london_map_factory.py`  | **Factory** that builds the London board                   |
| `tk_gui.py`              | tkinter user interface                                     |

## 🏗️ Design patterns

The architecture deliberately applies several GoF patterns, documented in the design
documents under [`docs/`](docs/):

- **Command** — each player action (`DrawTrainCardAction`, `ClaimRouteAction`,
  `DrawDestinationTicketsAction`) is an encapsulated command object.
- **Observer** — the GUI observes the game via `GameObserver`, keeping the model layer
  free of any UI dependency.
- **Factory** — `LondonMapFactory` constructs the board topology.

## ▶️ Running the game

Requires **Python 3** with the standard library only (including `tkinter`; no external
packages needed).

```bash
cd "Sprint 2"

# Launch the graphical version
python3 run_gui.py

# …or run the headless console version (prints lifecycle events)
python3 main.py
```

## 📄 Documentation

The design documents produced for each sprint are in [`docs/`](docs/):

- **[Sprint 1](docs/Sprint%201.pdf)** — domain analysis, UML class diagram, and dynamic models.
- **[Sprint 2](docs/Sprint%202.pdf)** — refined design and the object-oriented implementation.
- **[Sprint 3](docs/Sprint%203.pdf)** — extensions and final design rationale.

## 👥 Team 13 — "The Trainiacs"

- Nishal Paranagama
- Maheshan Peiris
- Sam Sutherland

---

*FIT3077 – Software Engineering: Architecture and Design · Monash University · Semester 1, 2026*
