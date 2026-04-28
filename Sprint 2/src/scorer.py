"""Scoring logic: route point values, longest continuous path, and
final score calculation including completed/incomplete tickets."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, List, Set, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from .board import Board, City, Route
    from .cards import DestinationTicket
    from .player import Player


# Standard Ticket to Ride route-length point table.
_ROUTE_POINTS: Dict[int, int] = {
    1: 1, 2: 2, 3: 4, 4: 7, 5: 10, 6: 15,
}

# Bonus awarded to whichever player has the Longest Continuous Path.
LONGEST_PATH_BONUS = 10


class Scorer:
    """Stateless helper. Kept as a class (not loose functions) so the
    Game owns one collaborator responsible for all scoring policy —
    making future rule tweaks (e.g. an alternate point table) a
    one-place change. See design rationale §1."""

    def points_for_route_length(self, length: int) -> int:
        if length not in _ROUTE_POINTS:
            raise ValueError(f"Unknown route length {length}.")
        return _ROUTE_POINTS[length]

    # -- destination-ticket scoring -------------------------------------

    def score_tickets(
        self, player: "Player", board: "Board"
    ) -> Tuple[int, List["DestinationTicket"], List["DestinationTicket"]]:
        """Return (delta, completed, incomplete) for a player's kept
        tickets. Completed tickets add their value; incomplete ones
        subtract it."""
        owned = board.routes_owned_by(player)
        completed, incomplete = [], []
        delta = 0
        for ticket in player.tickets:
            if self._cities_connected(
                ticket.start_city, ticket.end_city, owned
            ):
                completed.append(ticket)
                delta += ticket.point_value
            else:
                incomplete.append(ticket)
                delta -= ticket.point_value
        return delta, completed, incomplete

    # -- longest continuous path ---------------------------------------

    def longest_continuous_path(self, player: "Player") -> int:
        """Length (in train pieces) of the longest continuous path in
        the player's network. Each route may be used at most once. A
        path may revisit cities (the standard rule)."""
        routes = list(player.claimed_routes)
        if not routes:
            return 0
        adj: Dict["City", List[Tuple["City", "Route"]]] = defaultdict(list)
        for r in routes:
            adj[r.start_city].append((r.end_city, r))
            adj[r.end_city].append((r.start_city, r))

        best = 0

        def dfs(city, used: Set[int], total: int) -> None:
            nonlocal best
            if total > best:
                best = total
            for nxt, route in adj[city]:
                if id(route) in used:
                    continue
                used.add(id(route))
                dfs(nxt, used, total + route.length)
                used.remove(id(route))

        for start in adj:
            dfs(start, set(), 0)
        return best

    def assign_longest_path_bonus(
        self, players: Iterable["Player"]
    ) -> List["Player"]:
        """Return the list of players who tie for the longest path. All
        tied players receive the bonus per standard rules."""
        lengths = {p: self.longest_continuous_path(p) for p in players}
        if not lengths:
            return []
        top = max(lengths.values())
        if top == 0:
            return []
        return [p for p, n in lengths.items() if n == top]

    # -- final scoring -------------------------------------------------

    def compute_final_scores(
        self, players: List["Player"], board: "Board"
    ) -> Dict["Player", int]:
        """Apply ticket scoring and longest-path bonus to each player's
        running score. Returns the final score map. The running score
        already contains points awarded per route at claim time."""
        result: Dict["Player", int] = {}
        for p in players:
            delta, _, _ = self.score_tickets(p, board)
            p.add_score(delta)
        for p in self.assign_longest_path_bonus(players):
            p.add_score(LONGEST_PATH_BONUS)
        for p in players:
            result[p] = p.score
        return result

    # -- helpers --------------------------------------------------------

    def _cities_connected(
        self, a: "City", b: "City", routes: Iterable["Route"]
    ) -> bool:
        adj: Dict["City", List["City"]] = defaultdict(list)
        for r in routes:
            adj[r.start_city].append(r.end_city)
            adj[r.end_city].append(r.start_city)
        if a not in adj or b not in adj:
            return False
        seen: Set["City"] = {a}
        stack = [a]
        while stack:
            cur = stack.pop()
            if cur == b:
                return True
            for nxt in adj[cur]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return False
