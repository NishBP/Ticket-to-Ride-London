"""BoardCanvas — renders the game board (cities and routes) on a
tkinter Canvas widget.  Routes are drawn as segmented coloured lines
(one segment per train slot).  Claimed routes are overlaid with the
claiming player's colour.  Click events on routes are forwarded to the
TkGui controller via a callback."""

from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Dict, List, Optional, Tuple

from .board import Board, City, Route
from .enums import TrainColor

# ── colour look-up tables ──────────────────────────────────────────

COLOR_MAP: Dict[TrainColor, str] = {
    TrainColor.PINK:       "#E91E63",
    TrainColor.WHITE:      "#CFD8DC",
    TrainColor.BLUE:       "#1E88E5",
    TrainColor.YELLOW:     "#FDD835",
    TrainColor.ORANGE:     "#FB8C00",
    TrainColor.BLACK:      "#37474F",
    TrainColor.RED:        "#E53935",
    TrainColor.GREEN:      "#43A047",
    TrainColor.LOCOMOTIVE: "#78909C",
}

COLOR_OUTLINE: Dict[TrainColor, str] = {
    TrainColor.PINK:       "#AD1457",
    TrainColor.WHITE:      "#90A4AE",
    TrainColor.BLUE:       "#1565C0",
    TrainColor.YELLOW:     "#F9A825",
    TrainColor.ORANGE:     "#EF6C00",
    TrainColor.BLACK:      "#263238",
    TrainColor.RED:        "#C62828",
    TrainColor.GREEN:      "#2E7D32",
    TrainColor.LOCOMOTIVE: "#546E7A",
}

# Text colour that contrasts with the card/route fill.
TEXT_ON_COLOR: Dict[TrainColor, str] = {
    TrainColor.PINK: "white", TrainColor.WHITE: "black",
    TrainColor.BLUE: "white", TrainColor.YELLOW: "black",
    TrainColor.ORANGE: "black", TrainColor.BLACK: "white",
    TrainColor.RED: "white", TrainColor.GREEN: "white",
    TrainColor.LOCOMOTIVE: "white",
}

# Drawing constants
CITY_RADIUS = 14
ROUTE_WIDTH = 12
SEGMENT_GAP = 12
CITY_MARGIN = 22  # keep segments clear of the city node


class BoardCanvas:
    """Renders cities and routes on a tkinter Canvas."""

    def __init__(
        self,
        parent: tk.Widget,
        board: Board,
        on_route_click: Optional[Callable[[Route], None]] = None,
        width: int = 950,
        height: int = 620,
    ) -> None:
        self._board = board
        self._on_route_click = on_route_click

        self._canvas = tk.Canvas(
            parent, width=width, height=height,
            bg="#F5F0E8", highlightthickness=0,
        )
        self._canvas.pack(fill=tk.BOTH, expand=True)

        # city‑name → (x, y)
        self._city_pos: Dict[str, Tuple[int, int]] = {
            c.name: c.position for c in board.cities
        }

        # tag string → Route (for click dispatch)
        self._route_tags: Dict[str, Route] = {}
        # id(route) → list of canvas‑item ids (for redraw)
        self._route_items: Dict[int, List[int]] = {}

        self._draw_board()

    # ── public API ──────────────────────────────────────────────────

    @property
    def canvas(self) -> tk.Canvas:
        return self._canvas

    def redraw_route(self, route: Route) -> None:
        """Re‑colour an already‑drawn route after it has been claimed."""
        items = self._route_items.get(id(route), [])
        if route.is_claimed and items:
            player_hex = _player_colour_hex(route.claimed_by.colour)
            for item_id in items:
                self._canvas.itemconfigure(item_id, fill=player_hex)

    # ── internal drawing helpers ────────────────────────────────────

    def _draw_board(self) -> None:
        self._draw_routes()
        self._draw_cities()

    def _draw_cities(self) -> None:
        for city in self._board.cities:
            x, y = city.position
            r = CITY_RADIUS
            # shadow
            self._canvas.create_oval(
                x - r + 2, y - r + 2, x + r + 2, y + r + 2,
                fill="#C8C8C8", outline="",
            )
            # node
            self._canvas.create_oval(
                x - r, y - r, x + r, y + r,
                fill="#FFFFFF", outline="#555555", width=2,
            )
            # label
            self._canvas.create_text(
                x, y - r - 10, text=city.name,
                font=("Segoe UI", 8, "bold"), fill="#333333",
            )

    def _draw_routes(self) -> None:
        # detect parallel routes (same city pair) for offset
        pair_counts: Dict[tuple, int] = {}
        for route in self._board.routes:
            key = tuple(sorted([route.start_city.name, route.end_city.name]))
            idx = pair_counts.get(key, 0)
            pair_counts[key] = idx + 1
            self._draw_single_route(route, idx)

    def _draw_single_route(self, route: Route, parallel_idx: int) -> None:
        x1, y1 = self._city_pos[route.start_city.name]
        x2, y2 = self._city_pos[route.end_city.name]

        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist == 0:
            return

        ux, uy = dx / dist, dy / dist   # unit along route
        px, py = -uy, ux                 # perpendicular

        # offset for parallel routes
        offset = (parallel_idx - 0) * 12
        x1, y1 = x1 + px * offset, y1 + py * offset
        x2, y2 = x2 + px * offset, y2 + py * offset

        # shorten to avoid overlapping city circles
        x1 += ux * CITY_MARGIN;  y1 += uy * CITY_MARGIN
        x2 -= ux * CITY_MARGIN;  y2 -= uy * CITY_MARGIN
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist <= 0:
            return

        n = route.length
        total_gaps = SEGMENT_GAP * max(n - 1, 0)
        seg_len = (dist - total_gaps) / n if n else dist

        fill = COLOR_MAP.get(route.colour, "#888888")
        outline = COLOR_OUTLINE.get(route.colour, "#555555")

        tag = f"route_{id(route)}"
        self._route_tags[tag] = route
        items: List[int] = []

        for i in range(n):
            t0 = (i * (seg_len + SEGMENT_GAP)) / dist
            t1 = (i * (seg_len + SEGMENT_GAP) + seg_len) / dist
            sx, sy = x1 + dx * t0, y1 + dy * t0
            ex, ey = x1 + dx * t1, y1 + dy * t1

            border = self._canvas.create_line(
                sx, sy, ex, ey,
                width=ROUTE_WIDTH + 4,
                fill=outline,
                capstyle=tk.ROUND,
                tags=(tag, "route"),
            )

            item = self._canvas.create_line(
                sx, sy, ex, ey,
                width=ROUTE_WIDTH, fill=fill,
                capstyle=tk.ROUND, tags=(tag, "route"),
            )
            items.append(item)

        self._route_items[id(route)] = items

        # bind click on this tag
        self._canvas.tag_bind(tag, "<Button-1>", lambda e, r=route: self._handle_click(r))

    def _handle_click(self, route: Route) -> None:
        if self._on_route_click:
            self._on_route_click(route)


# ── utility ─────────────────────────────────────────────────────────

def _player_colour_hex(colour_name: str) -> str:
    """Map a Player.colour string to a hex value for display."""
    _MAP = {
        "red": "#D32F2F", "blue": "#1976D2", "green": "#388E3C",
        "yellow": "#FBC02D", "purple": "#7B1FA2", "orange": "#F57C00",
        "pink": "#E91E63", "black": "#424242", "white": "#90A4AE",
    }
    return _MAP.get(colour_name.lower(), "#795548")
