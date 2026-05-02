"""Dialog windows used by TkGui for multi-step player interactions.

ClaimRouteDialog  — lets the player choose which cards to spend.
TicketChoiceDialog — lets the player choose which destination tickets to keep.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, TYPE_CHECKING

from .board_canvas import COLOR_MAP, TEXT_ON_COLOR
from .cards import DestinationTicket, TrainCard
from .enums import TrainColor

if TYPE_CHECKING:
    from .board import Route
    from .player import Player


# ═══════════════════════════════════════════════════════════════════
# ClaimRouteDialog
# ═══════════════════════════════════════════════════════════════════

class ClaimRouteDialog(tk.Toplevel):
    """Modal dialog that lets the current player select cards from their
    hand to pay for a route.  On confirmation the chosen TrainCard
    objects are available via ``self.result``."""

    def __init__(
        self,
        parent: tk.Widget,
        route: "Route",
        player: "Player",
    ) -> None:
        super().__init__(parent)
        self.title("Claim Route")
        self.resizable(False, False)
        self.grab_set()

        self._route = route
        self._player = player
        self.result: Optional[List[TrainCard]] = None

        # group hand by colour
        self._hand_counts: Dict[TrainColor, int] = {}
        for card in player.hand:
            self._hand_counts[card.colour] = self._hand_counts.get(card.colour, 0) + 1

        self._spinvars: Dict[TrainColor, tk.IntVar] = {}
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.wait_window()

    # ── UI construction ─────────────────────────────────────────────

    def _build_ui(self) -> None:
        pad = dict(padx=10, pady=4)

        # header
        route_colour = self._route.colour.value
        header = (
            f"{self._route.start_city.name}  →  {self._route.end_city.name}\n"
            f"Length: {self._route.length}   Colour: {route_colour}"
        )
        tk.Label(
            self, text=header, font=("Segoe UI", 11, "bold"),
            justify=tk.CENTER,
        ).pack(**pad)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, **pad)
        tk.Label(self, text="Select cards to spend:", font=("Segoe UI", 10)).pack(**pad)

        # one row per colour the player actually holds
        frm = tk.Frame(self)
        frm.pack(**pad)

        eligible = self._eligible_colours()
        row = 0
        for colour in TrainColor:
            if colour not in self._hand_counts:
                continue
            avail = self._hand_counts[colour]
            if colour not in eligible and colour is not TrainColor.LOCOMOTIVE:
                continue
            var = tk.IntVar(value=0)
            self._spinvars[colour] = var

            hex_col = COLOR_MAP.get(colour, "#888")
            txt_col = TEXT_ON_COLOR.get(colour, "black")

            lbl = tk.Label(
                frm, text=f"  {colour.value.upper()}  ",
                bg=hex_col, fg=txt_col, font=("Segoe UI", 9, "bold"),
                width=12, relief=tk.RAISED,
            )
            lbl.grid(row=row, column=0, padx=4, pady=2)

            spin = tk.Spinbox(
                frm, from_=0, to=avail, width=4, textvariable=var,
                font=("Segoe UI", 10),
            )
            spin.grid(row=row, column=1, padx=4, pady=2)

            tk.Label(frm, text=f"/ {avail}", font=("Segoe UI", 9)).grid(
                row=row, column=2, padx=4, pady=2,
            )
            row += 1

        # total indicator
        self._total_label = tk.Label(
            self, text="", font=("Segoe UI", 10, "bold"),
        )
        self._total_label.pack(**pad)
        self._update_total()

        # watch spinbox changes
        for var in self._spinvars.values():
            var.trace_add("write", lambda *_: self._update_total())

        # buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=8)
        tk.Button(
            btn_frame, text="Claim", width=10, command=self._on_confirm,
            bg="#43A047", fg="white", font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=6)
        tk.Button(
            btn_frame, text="Cancel", width=10, command=self._on_cancel,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=6)

    # ── helpers ──────────────────────────────────────────────────────

    def _eligible_colours(self) -> set:
        """Colours that are valid payment for this route."""
        if self._route.colour is TrainColor.LOCOMOTIVE:
            # grey route — any single colour works
            return set(self._hand_counts.keys())
        return {self._route.colour, TrainColor.LOCOMOTIVE}

    def _update_total(self) -> None:
        total = sum(v.get() for v in self._spinvars.values())
        needed = self._route.length
        colour = "green" if total == needed else "red"
        self._total_label.config(
            text=f"Total selected: {total} / {needed} required",
            fg=colour,
        )

    def _on_confirm(self) -> None:
        # build the list of TrainCard objects from the player's hand
        selected: List[TrainCard] = []
        hand_copy = list(self._player.hand)
        for colour, var in self._spinvars.items():
            count = var.get()
            for _ in range(count):
                for card in hand_copy:
                    if card.colour is colour:
                        selected.append(card)
                        hand_copy.remove(card)
                        break
        self.result = selected
        self.destroy()

    def _on_cancel(self) -> None:
        self.result = None
        self.destroy()


# ═══════════════════════════════════════════════════════════════════
# TicketChoiceDialog
# ═══════════════════════════════════════════════════════════════════

class TicketChoiceDialog(tk.Toplevel):
    """Modal dialog showing offered destination tickets and letting
    the player choose which ones to keep (minimum ``min_keep``)."""

    def __init__(
        self,
        parent: tk.Widget,
        offered: List[DestinationTicket],
        min_keep: int = 1,
    ) -> None:
        super().__init__(parent)
        self.title("Choose Destination Tickets")
        self.resizable(False, False)
        self.grab_set()

        self._offered = offered
        self._min_keep = min_keep
        self.result: Optional[List[int]] = None   # kept indices

        self._check_vars: List[tk.BooleanVar] = []
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.wait_window()

    def _build_ui(self) -> None:
        pad = dict(padx=12, pady=4)

        tk.Label(
            self,
            text=f"Keep at least {self._min_keep} ticket(s):",
            font=("Segoe UI", 11, "bold"),
        ).pack(**pad)

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, **pad)

        for i, ticket in enumerate(self._offered):
            var = tk.BooleanVar(value=True)
            self._check_vars.append(var)

            text = (
                f"{ticket.start_city.name}  →  {ticket.end_city.name}"
                f"   ({ticket.point_value} pts)"
            )
            cb = tk.Checkbutton(
                self, text=text, variable=var,
                font=("Segoe UI", 10), anchor=tk.W,
            )
            cb.pack(fill=tk.X, **pad)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)
        tk.Button(
            btn_frame, text="Confirm", width=10, command=self._on_confirm,
            bg="#1E88E5", fg="white", font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=6)
        tk.Button(
            btn_frame, text="Cancel", width=10, command=self._on_cancel,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=6)

    def _on_confirm(self) -> None:
        kept = [i for i, v in enumerate(self._check_vars) if v.get()]
        if len(kept) < self._min_keep:
            tk.messagebox.showwarning(
                "Not enough tickets",
                f"You must keep at least {self._min_keep} ticket(s).",
                parent=self,
            )
            return
        self.result = kept
        self.destroy()

    def _on_cancel(self) -> None:
        self.result = None
        self.destroy()
