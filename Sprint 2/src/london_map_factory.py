"""Factory that builds the London map and the matching ticket / card
decks. Keeping this data in a dedicated builder lets the rest of the
system stay map-agnostic — see design rationale §5 (Factory pattern).

The exact route layout below is the one shown in the Sprint 2 brief
illustration of the London Ticket to Ride board. Coordinates are
rough screen positions used by the GUI layer to draw cities; the
model itself does not depend on them."""

from __future__ import annotations
from typing import Dict, List, Tuple
from .board import Board, City, Route
from .cards import DestinationTicket, TrainCard
from .decks import DestinationTicketDeck, TrainCardDeck
from .enums import TrainColor


# (name, x, y)
_CITY_DEFS: List[Tuple[str, int, int]] = [
    ("King's Cross",      420, 90),
    ("Regent's Park",     280, 90),
    ("Brick Lane",        820, 160),
    ("Baker Street",      150, 180),
    ("The Charterhouse",  600, 190),
    ("British Museum",    370, 270),
    ("St Paul's",         620, 280),
    ("Tower of London",   830, 380),
    ("Piccadilly Circus", 320, 380),
    ("Covent Garden",     460, 360),
    ("Trafalgar Square",  390, 430),
    ("Globe Theatre",     610, 380),
    ("Hyde Park",         180, 510),
    ("Buckingham Palace", 280, 540),
    ("Big Ben",           430, 540),
    ("Waterloo",          530, 460),
    ("Elephant & Castle", 620, 560),
]

# (city_a, city_b, length, colour)
_ROUTE_DEFS: List[Tuple[str, str, int, TrainColor]] = [
    # Top / north-west
    ("Regent's Park",     "King's Cross",        3, TrainColor.GREEN),
    ("Regent's Park",     "Baker Street",        2, TrainColor.BLUE),
    ("Regent's Park",     "British Museum",      3, TrainColor.YELLOW),

    # Baker Street / west side
    ("Baker Street",      "British Museum",      4, TrainColor.ORANGE),
    ("Baker Street",      "Hyde Park",           4, TrainColor.BLACK),
    ("Baker Street",      "Piccadilly Circus",   4, TrainColor.LOCOMOTIVE),

    # British Museum / centre-left
    ("British Museum",    "Piccadilly Circus",   2, TrainColor.LOCOMOTIVE),
    ("British Museum",    "Covent Garden",       1, TrainColor.LOCOMOTIVE),
    ("British Museum",    "Covent Garden",       1, TrainColor.LOCOMOTIVE),
    ("British Museum",    "The Charterhouse",    4, TrainColor.BLUE),
    ("British Museum",    "King's Cross",        2, TrainColor.BLACK),

    # North / north-east
    ("King's Cross",      "The Charterhouse",    3, TrainColor.PINK),
    ("The Charterhouse",  "Brick Lane",          3, TrainColor.GREEN),
    ("The Charterhouse",  "St Paul's",           1, TrainColor.BLACK),
    ("Brick Lane",        "St Paul's",           3, TrainColor.ORANGE),
    ("Brick Lane",        "Tower of London",     3, TrainColor.BLUE),

    # Piccadilly / Hyde Park / Buckingham Palace
    ("Piccadilly Circus", "Hyde Park",           2, TrainColor.LOCOMOTIVE),
    ("Piccadilly Circus", "Hyde Park",           2, TrainColor.LOCOMOTIVE),
    ("Piccadilly Circus", "Covent Garden",       1, TrainColor.GREEN),
    ("Piccadilly Circus", "Covent Garden",       1, TrainColor.YELLOW),
    ("Piccadilly Circus", "Buckingham Palace",   2, TrainColor.PINK),
    ("Piccadilly Circus", "Trafalgar Square",    1, TrainColor.BLUE),
    ("Piccadilly Circus", "Trafalgar Square",    1, TrainColor.ORANGE),
    ("Hyde Park",         "Buckingham Palace",   1, TrainColor.ORANGE),
    ("Hyde Park",         "Buckingham Palace",   1, TrainColor.YELLOW),

    # Trafalgar / Big Ben / Waterloo
    ("Trafalgar Square",  "Buckingham Palace",   2, TrainColor.LOCOMOTIVE),
    ("Trafalgar Square",  "Big Ben",             1, TrainColor.LOCOMOTIVE),
    ("Trafalgar Square",  "Waterloo",            2, TrainColor.LOCOMOTIVE),
    ("Buckingham Palace", "Big Ben",             2, TrainColor.GREEN),
    ("Big Ben",           "Elephant & Castle",   3, TrainColor.YELLOW),
    ("Waterloo",          "Elephant & Castle",   2, TrainColor.ORANGE),

    # Covent Garden / St Paul's / Globe Theatre
    ("Covent Garden",     "St Paul's",           3, TrainColor.LOCOMOTIVE),
    ("Covent Garden",     "St Paul's",           3, TrainColor.LOCOMOTIVE),
    ("Covent Garden",     "Trafalgar Square",    1, TrainColor.BLACK),
    ("Covent Garden",     "Trafalgar Square",    1, TrainColor.PINK),

    # East / south-east
    ("St Paul's",         "Tower of London",     3, TrainColor.YELLOW),
    ("St Paul's",         "Tower of London",     3, TrainColor.PINK),
    ("St Paul's",         "Globe Theatre",       1, TrainColor.LOCOMOTIVE),
    ("St Paul's",         "Globe Theatre",       1, TrainColor.LOCOMOTIVE),
    ("Globe Theatre",     "Tower of London",     3, TrainColor.LOCOMOTIVE),
    ("Globe Theatre",     "Elephant & Castle",   2, TrainColor.GREEN),
    ("Elephant & Castle", "Tower of London",     4, TrainColor.BLACK),
    ("Waterloo",          "Big Ben",             1, TrainColor.BLUE),
    ("Waterloo",          "Globe Theatre",       2, TrainColor.PINK),
]
# Original Routes Design
# _ROUTE_DEFS: List[Tuple[str, str, int, TrainColor]] = [
#     ("King's Cross",      "Regent's Park",      5, TrainColor.RED),
#     ("King's Cross",      "Brick Lane",         5, TrainColor.WHITE),
#     ("King's Cross",      "The Charterhouse",   2, TrainColor.GREEN),
#     ("Regent's Park",     "Baker Street",       1, TrainColor.LOCOMOTIVE),
#     ("Regent's Park",     "Hyde Park",          6, TrainColor.PINK),
#     ("Brick Lane",        "The Charterhouse",   4, TrainColor.YELLOW),
#     ("Brick Lane",        "Tower of London",    4, TrainColor.LOCOMOTIVE),
#     ("Baker Street",      "British Museum",     1, TrainColor.LOCOMOTIVE),
#     ("Baker Street",      "Piccadilly Circus",  5, TrainColor.BLUE),
#     ("The Charterhouse",  "St Paul's",          1, TrainColor.LOCOMOTIVE),
#     ("British Museum",    "Piccadilly Circus",  2, TrainColor.GREEN),
#     ("British Museum",    "Covent Garden",      1, TrainColor.LOCOMOTIVE),
#     ("St Paul's",         "Covent Garden",      1, TrainColor.LOCOMOTIVE),
#     ("St Paul's",         "Globe Theatre",      3, TrainColor.RED),
#     ("Tower of London",   "Globe Theatre",      4, TrainColor.BLACK),
#     ("Tower of London",   "Elephant & Castle",  7, TrainColor.YELLOW),
#     ("Piccadilly Circus", "Trafalgar Square",   2, TrainColor.PINK),
#     ("Covent Garden",     "Trafalgar Square",   3, TrainColor.LOCOMOTIVE),
#     ("Globe Theatre",     "Waterloo",           3, TrainColor.YELLOW),
#     ("Hyde Park",         "Buckingham Palace",  2, TrainColor.LOCOMOTIVE),
#     ("Buckingham Palace", "Big Ben",            2, TrainColor.LOCOMOTIVE),
#     ("Trafalgar Square",  "Big Ben",            2, TrainColor.WHITE),
#     ("Big Ben",           "Waterloo",           3, TrainColor.LOCOMOTIVE),
#     ("Waterloo",          "Elephant & Castle",  3, TrainColor.LOCOMOTIVE),
# ]

# (start, end, points)
_TICKET_DEFS: List[Tuple[str, str, int]] = [
    ("Baker Street",      "British Museum", 1),
    ("Baker Street",      "Piccadilly Circus", 1),
    ("Buckingham Palace", "Big Ben", 2),
    ("British Museum",    "St Paul's", 2),
    ("Piccadilly Circus", "Waterloo", 2),
    ("St Paul's",         "Globe Theatre", 2),
    ("Trafalgar Square",  "Waterloo", 2),
    ("Trafalgar Square",  "Tower of London", 3),
    ("Hyde Park",         "Piccadilly Circus", 3),
    ("Covent Garden",     "Globe Theatre", 3),
    ("Globe Theatre",     "Elephant & Castle", 3),
    ("Baker Street",      "Trafalgar Square", 4),
    ("Buckingham Palace", "Waterloo", 4),
    ("Covent Garden",     "Tower of London", 4),
    ("Regent's Park",     "British Museum", 5),
    ("Regent's Park",     "King's Cross", 5),
    ("King's Cross",      "British Museum", 5),
    ("Big Ben",           "Elephant & Castle", 5),
    ("Hyde Park",         "Big Ben", 6),
    ("The Charterhouse",  "Brick Lane", 6),
]


# _TICKET_DEFS: List[Tuple[str, str, int]] = [
#     ("King's Cross",      "Buckingham Palace", 6),
#     ("Baker Street",      "Tower of London",   5),
#     ("Hyde Park",         "Brick Lane",        7),
#     ("Trafalgar Square",  "Globe Theatre",     4),
#     ("Regent's Park",     "Elephant & Castle", 8),
#     ("Piccadilly Circus", "Waterloo",          3),
#     ("British Museum",    "Globe Theatre",     4),
#     ("Hyde Park",         "St Paul's",         5),
#     ("Big Ben",           "Brick Lane",        6),
#     ("Buckingham Palace", "Tower of London",   7),
# ]

# London deck is 6 cards of 6 colours, with 8 locomotives. 
_DECK_COMPOSITION: Dict[TrainColor, int] = {
    TrainColor.PINK: 6,
    TrainColor.BLUE: 6,
    TrainColor.YELLOW: 6,
    TrainColor.ORANGE: 6,
    TrainColor.BLACK: 6,
    TrainColor.GREEN: 6,
    TrainColor.LOCOMOTIVE: 8,
}


# Original Deck Design: 12 cards of 8 colours, plus 14 locomotives.
# Not useful for our London map
# _DECK_COMPOSITION: Dict[TrainColor, int] = {
#     TrainColor.PINK: 12,
#     TrainColor.WHITE: 12,
#     TrainColor.BLUE: 12,
#     TrainColor.YELLOW: 12,
#     TrainColor.ORANGE: 12,
#     TrainColor.BLACK: 12,
#     TrainColor.RED: 12,
#     TrainColor.GREEN: 12,
#     TrainColor.LOCOMOTIVE: 14,
# }


class LondonMapFactory:
    """Builds the immutable starting state for a London game."""

    def create_board(self) -> Board:
        cities: Dict[str, City] = {
            n: City(n, (x, y)) for n, x, y in _CITY_DEFS
        }
        routes = [
            Route(cities[a], cities[b], length, colour)
            for a, b, length, colour in _ROUTE_DEFS
        ]
        return Board(list(cities.values()), routes)

    def create_train_card_deck(self) -> TrainCardDeck:
        cards: List[TrainCard] = []
        for colour, count in _DECK_COMPOSITION.items():
            cards.extend(TrainCard(colour) for _ in range(count))
        deck = TrainCardDeck(cards)
        deck.shuffle()
        return deck

    def create_destination_ticket_deck(
        self, board: Board
    ) -> DestinationTicketDeck:
        tickets = [
            DestinationTicket(board.get_city(a), board.get_city(b), pts)
            for a, b, pts in _TICKET_DEFS
        ]
        deck = DestinationTicketDeck(tickets)
        deck.shuffle()
        return deck
