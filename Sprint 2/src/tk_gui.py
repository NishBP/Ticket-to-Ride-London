"""TkGui — main GUI controller for Ticket to Ride: London.

Implements ``GameObserver`` so the model pushes state changes into the
view.  User interactions are translated into ``Action`` objects and
dispatched through ``Game.perform_action()``.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Dict, List, Optional

from .actions import (
    ClaimRouteAction,
    DrawDestinationTicketsAction,
    DrawTrainCardAction,
)
from .board import Route
from .board_canvas import BoardCanvas, COLOR_MAP, TEXT_ON_COLOR, _player_colour_hex
from .cards import DestinationTicket, TrainCard
from .dialogs import ClaimRouteDialog, TicketChoiceDialog
from .enums import GamePhase, TrainColor
from .game import Game
from .game_observer import GameObserver
from .player import Player


class TkGui(GameObserver):
    """Top-level tkinter window that observes and drives a Game."""

    def __init__(self, game: Game) -> None:
        self._game = game
        self._root = tk.Tk()
        self._root.title("Ticket to Ride — London")
        self._root.configure(bg="#ECEFF1")
        self._root.minsize(1300, 700)

        self._hand_visible = False  # hidden by default (hot-seat play)

        # widget refs filled by _build_layout
        self._status_label: Optional[tk.Label] = None
        self._phase_label: Optional[tk.Label] = None
        self._player_name_label: Optional[tk.Label] = None
        self._score_label: Optional[tk.Label] = None
        self._trains_label: Optional[tk.Label] = None
        self._hand_frame: Optional[tk.Frame] = None
        self._ticket_frame: Optional[tk.Frame] = None
        self._toggle_btn: Optional[tk.Button] = None
        self._face_up_frames: List[tk.Frame] = []
        self._deck_count_label: Optional[tk.Label] = None
        self._ticket_deck_label: Optional[tk.Label] = None
        self._board_canvas: Optional[BoardCanvas] = None

        self._build_layout()
        game.add_observer(self)

    # ══════════════════════════════════════════════════════════════
    #  Layout construction
    # ══════════════════════════════════════════════════════════════

    def _build_layout(self) -> None:
        # ── status bar (top) ────────────────────────────────────
        status_bar = tk.Frame(self._root, bg="#37474F", height=44)
        status_bar.pack(fill=tk.X, side=tk.TOP)
        status_bar.pack_propagate(False)

        self._status_label = tk.Label(
            status_bar, text="Setting up…",
            font=("Segoe UI", 13, "bold"), fg="white", bg="#37474F",
        )
        self._status_label.pack(side=tk.LEFT, padx=16)

        self._phase_label = tk.Label(
            status_bar, text="",
            font=("Segoe UI", 10), fg="#B0BEC5", bg="#37474F",
        )
        self._phase_label.pack(side=tk.RIGHT, padx=16)

        # ── main body (three columns) ──────────────────────────
        body = tk.Frame(self._root, bg="#ECEFF1")
        body.pack(fill=tk.BOTH, expand=True)

        # left — player panel
        self._build_player_panel(body)

        # right — decks & face-up
        self._build_deck_panel(body)

        # center — board canvas (takes remaining space)
        center = tk.Frame(body, bg="#ECEFF1")
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=4)

        self._board_canvas = BoardCanvas(
            center, self._game.board,
            on_route_click=self._on_route_clicked,
        )

    # ── left panel ──────────────────────────────────────────────

    def _build_player_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(parent, bg="#FFFFFF", width=260, relief=tk.RIDGE, bd=1)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(6, 0), pady=6)
        panel.pack_propagate(False)

        tk.Label(
            panel, text="CURRENT PLAYER", font=("Segoe UI", 9, "bold"),
            fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(10, 0))

        self._player_name_label = tk.Label(
            panel, text="—", font=("Segoe UI", 16, "bold"),
            fg="#333", bg="#FFFFFF",
        )
        self._player_name_label.pack(pady=(2, 6))

        info = tk.Frame(panel, bg="#FFFFFF")
        info.pack(fill=tk.X, padx=14)

        tk.Label(info, text="Score:", font=("Segoe UI", 10), bg="#FFFFFF",
                 anchor=tk.W).grid(row=0, column=0, sticky=tk.W)
        self._score_label = tk.Label(
            info, text="0", font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF", anchor=tk.W,
        )
        self._score_label.grid(row=0, column=1, sticky=tk.W, padx=6)

        tk.Label(info, text="Trains:", font=("Segoe UI", 10), bg="#FFFFFF",
                 anchor=tk.W).grid(row=1, column=0, sticky=tk.W)
        self._trains_label = tk.Label(
            info, text="—", font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF", anchor=tk.W,
        )
        self._trains_label.grid(row=1, column=1, sticky=tk.W, padx=6)

        # toggle visibility
        self._toggle_btn = tk.Button(
            panel, text="👁  Show Hand", width=18,
            command=self._toggle_hand_visibility,
            font=("Segoe UI", 9), relief=tk.GROOVE,
        )
        self._toggle_btn.pack(pady=(12, 4))

        # hand of cards
        tk.Label(
            panel, text="Hand", font=("Segoe UI", 9, "bold"),
            fg="#78909C", bg="#FFFFFF",
        ).pack()
        self._hand_frame = tk.Frame(panel, bg="#FFFFFF")
        self._hand_frame.pack(fill=tk.X, padx=10, pady=4)

        # destination tickets
        tk.Label(
            panel, text="Tickets", font=("Segoe UI", 9, "bold"),
            fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(10, 0))
        self._ticket_frame = tk.Frame(panel, bg="#FFFFFF")
        self._ticket_frame.pack(fill=tk.X, padx=10, pady=4)

        # route scoring table
        # , (5, 10), (6, 15) - 5 and 6 length routes not in the London map
        tk.Label(
            panel, text="Route Scoring", font=("Segoe UI", 9, "bold"),
            fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(10, 0))
        scoring_frame = tk.Frame(panel, bg="#FFFFFF")
        scoring_frame.pack(fill=tk.X, padx=10, pady=4)
        tk.Label(
            scoring_frame, text="Length  Points",
            font=("Segoe UI", 8, "bold"), bg="#FFFFFF", anchor=tk.W,
        ).pack(fill=tk.X)
        for length, points in [(1, 1), (2, 2), (3, 4), (4, 7)]:
            tk.Label(
                scoring_frame, text=f"  {length}        {points}",
                font=("Segoe UI", 8), bg="#FFFFFF", anchor=tk.W,
            ).pack(fill=tk.X)

    # ── right panel ─────────────────────────────────────────────

    def _build_deck_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(parent, bg="#FFFFFF", width=210, relief=tk.RIDGE, bd=1)
        panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 6), pady=6)
        panel.pack_propagate(False)

        tk.Label(
            panel, text="FACE-UP CARDS",
            font=("Segoe UI", 9, "bold"), fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(10, 4))

        # 5 face-up slots
        self._face_up_frames = []
        for i in range(5):
            frm = tk.Frame(
                panel, width=180, height=42,
                bg="#E0E0E0", relief=tk.RAISED, bd=1,
                cursor="hand2",
            )
            frm.pack(padx=12, pady=3)
            frm.pack_propagate(False)

            lbl = tk.Label(
                frm, text="empty", font=("Segoe UI", 9),
                bg="#E0E0E0", fg="#999",
            )
            lbl.pack(expand=True)
            frm.bind("<Button-1>", lambda e, idx=i: self._on_face_up_click(idx))
            lbl.bind("<Button-1>", lambda e, idx=i: self._on_face_up_click(idx))
            self._face_up_frames.append(frm)

        # draw from deck
        tk.Label(
            panel, text="TRAIN DECK",
            font=("Segoe UI", 9, "bold"), fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(14, 2))

        deck_btn = tk.Frame(
            panel, width=180, height=42, bg="#546E7A",
            relief=tk.RAISED, bd=1, cursor="hand2",
        )
        deck_btn.pack(padx=12, pady=3)
        deck_btn.pack_propagate(False)
        deck_lbl = tk.Label(
            deck_btn, text="🂠  Draw from Deck",
            font=("Segoe UI", 9, "bold"), fg="white", bg="#546E7A",
        )
        deck_lbl.pack(expand=True)
        deck_btn.bind("<Button-1>", lambda e: self._on_deck_draw())
        deck_lbl.bind("<Button-1>", lambda e: self._on_deck_draw())

        self._deck_count_label = tk.Label(
            panel, text="Remaining: —", font=("Segoe UI", 9),
            fg="#78909C", bg="#FFFFFF",
        )
        self._deck_count_label.pack()

        # ticket deck
        tk.Label(
            panel, text="TICKETS",
            font=("Segoe UI", 9, "bold"), fg="#78909C", bg="#FFFFFF",
        ).pack(pady=(18, 2))

        tkt_btn = tk.Frame(
            panel, width=180, height=42, bg="#1E88E5",
            relief=tk.RAISED, bd=1, cursor="hand2",
        )
        tkt_btn.pack(padx=12, pady=3)
        tkt_btn.pack_propagate(False)
        tkt_lbl = tk.Label(
            tkt_btn, text="🎫  Draw Tickets",
            font=("Segoe UI", 9, "bold"), fg="white", bg="#1E88E5",
        )
        tkt_lbl.pack(expand=True)
        tkt_btn.bind("<Button-1>", lambda e: self._on_ticket_draw())
        tkt_lbl.bind("<Button-1>", lambda e: self._on_ticket_draw())

        self._ticket_deck_label = tk.Label(
            panel, text="Remaining: —", font=("Segoe UI", 9),
            fg="#78909C", bg="#FFFFFF",
        )
        self._ticket_deck_label.pack()

    # ══════════════════════════════════════════════════════════════
    #  Visibility toggle
    # ══════════════════════════════════════════════════════════════

    def _toggle_hand_visibility(self) -> None:
        self._hand_visible = not self._hand_visible
        text = "🙈  Hide Hand" if self._hand_visible else "👁  Show Hand"
        self._toggle_btn.config(text=text)
        self._refresh_player_panel()

    # ══════════════════════════════════════════════════════════════
    #  UI refresh helpers
    # ══════════════════════════════════════════════════════════════

    def _refresh_all(self) -> None:
        self._refresh_status()
        self._refresh_player_panel()
        self._refresh_face_up()
        self._refresh_deck_counts()

    def _refresh_status(self) -> None:
        p = self._game.current_player
        phase = self._game.phase
        self._status_label.config(text=f"🚂  {p.name}'s turn")
        draws = self._game.draws_remaining_this_turn
        phase_text = f"{phase.name}   |   Draws left: {draws}"
        self._phase_label.config(text=phase_text)

    def _refresh_player_panel(self) -> None:
        p = self._game.current_player
        colour_hex = _player_colour_hex(p.colour)
        self._player_name_label.config(text=p.name, fg=colour_hex)
        self._score_label.config(text=str(p.score))
        self._trains_label.config(text=str(p.remaining_trains))

        # hand
        for w in self._hand_frame.winfo_children():
            w.destroy()

        if self._hand_visible:
            counts: Dict[TrainColor, int] = {}
            for card in p.hand:
                counts[card.colour] = counts.get(card.colour, 0) + 1
            for colour, cnt in sorted(counts.items(), key=lambda x: x[0].value):
                hex_c = COLOR_MAP.get(colour, "#888")
                txt_c = TEXT_ON_COLOR.get(colour, "black")
                lbl = tk.Label(
                    self._hand_frame,
                    text=f"  {colour.value.upper()}: {cnt}  ",
                    bg=hex_c, fg=txt_c, font=("Segoe UI", 8, "bold"),
                    relief=tk.RAISED, padx=4, pady=1,
                )
                lbl.pack(fill=tk.X, pady=1)
        else:
            tk.Label(
                self._hand_frame, text="(hidden)",
                font=("Segoe UI", 9, "italic"), fg="#BDBDBD", bg="#FFFFFF",
            ).pack()

        # tickets — always hidden behind a count to protect secrecy
        for w in self._ticket_frame.winfo_children():
            w.destroy()

        if self._hand_visible:
            for t in p.tickets:
                txt = f"{t.start_city.name} → {t.end_city.name}  ({t.point_value}pts)"
                tk.Label(
                    self._ticket_frame, text=txt,
                    font=("Segoe UI", 8), bg="#FFFFFF", anchor=tk.W,
                ).pack(fill=tk.X)
        else:
            tk.Label(
                self._ticket_frame,
                text=f"{len(p.tickets)} ticket(s) held",
                font=("Segoe UI", 9, "italic"), fg="#BDBDBD", bg="#FFFFFF",
            ).pack()

    def _refresh_face_up(self) -> None:
        cards = self._game.face_up_area.cards
        for i, frm in enumerate(self._face_up_frames):
            card = cards[i] if i < len(cards) else None
            for w in frm.winfo_children():
                w.destroy()
            if card is None:
                frm.config(bg="#E0E0E0")
                tk.Label(frm, text="empty", font=("Segoe UI", 9),
                         bg="#E0E0E0", fg="#999").pack(expand=True)
            else:
                hex_c = COLOR_MAP.get(card.colour, "#888")
                txt_c = TEXT_ON_COLOR.get(card.colour, "black")
                frm.config(bg=hex_c)
                label_text = card.colour.value.upper()
                if card.is_locomotive:
                    label_text = "★ LOCOMOTIVE ★"
                lbl = tk.Label(
                    frm, text=label_text,
                    font=("Segoe UI", 9, "bold"), bg=hex_c, fg=txt_c,
                )
                lbl.pack(expand=True)
                lbl.bind("<Button-1>", lambda e, idx=i: self._on_face_up_click(idx))

    def _refresh_deck_counts(self) -> None:
        self._deck_count_label.config(
            text=f"Remaining: {self._game.train_card_deck.remaining}",
        )
        self._ticket_deck_label.config(
            text=f"Remaining: {self._game.destination_ticket_deck.remaining}",
        )

    # ══════════════════════════════════════════════════════════════
    #  Action dispatching (single error-handling point)
    # ══════════════════════════════════════════════════════════════

    def _dispatch_action(self, action) -> None:
        """Validate & execute *action*, showing an error dialog on failure."""
        try:
            self._game.perform_action(action)
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Invalid Action", str(exc), parent=self._root)

    # ── click handlers ──────────────────────────────────────────

    def _on_face_up_click(self, index: int) -> None:
        if self._game.phase in (GamePhase.GAME_OVER, GamePhase.SETUP):
            return
        action = DrawTrainCardAction(face_up_index=index)
        self._dispatch_action(action)

    def _on_deck_draw(self) -> None:
        if self._game.phase in (GamePhase.GAME_OVER, GamePhase.SETUP):
            return
        action = DrawTrainCardAction(face_up_index=None)
        self._dispatch_action(action)

    def _on_route_clicked(self, route: Route) -> None:
        if self._game.phase in (GamePhase.GAME_OVER, GamePhase.SETUP):
            return
        player = self._game.current_player
        dialog = ClaimRouteDialog(self._root, route, player)
        if dialog.result is not None:
            action = ClaimRouteAction(route, dialog.result)
            self._dispatch_action(action)

    def _on_ticket_draw(self) -> None:
        if self._game.phase in (GamePhase.GAME_OVER, GamePhase.SETUP):
            return
        # TODO: replace with game.peek_destination_offer() when Sam
        # implements it.  Temporary: peek directly at the deck internals.
        deck = self._game.destination_ticket_deck
        if deck.remaining == 0:
            messagebox.showinfo("Empty", "No tickets left.", parent=self._root)
            return
        count = min(3, deck.remaining)
        peeked = list(reversed(deck._tickets[-count:]))

        dialog = TicketChoiceDialog(self._root, peeked, min_keep=1)
        if dialog.result is not None:
            action = DrawDestinationTicketsAction(dialog.result, min_keep=1)
            self._dispatch_action(action)

    # ══════════════════════════════════════════════════════════════
    #  GameObserver implementation
    # ══════════════════════════════════════════════════════════════

    def on_game_started(self) -> None:
        self._status_label.config(text="Dealing starting hands…")

    def on_setup_complete(self) -> None:
        self._hand_visible = False
        self._refresh_all()

    def on_turn_started(self, player: Player) -> None:
        self._hand_visible = False
        self._toggle_btn.config(text="👁  Show Hand")
        self._refresh_all()

    def on_turn_ended(self, player: Player) -> None:
        pass  # refresh happens in on_turn_started

    def on_train_card_drawn(
        self, player: Player, card: TrainCard, from_face_up: bool,
    ) -> None:
        self._refresh_face_up()
        self._refresh_player_panel()
        self._refresh_deck_counts()
        self._refresh_status()

    def on_route_claimed(self, player: Player, route: Route) -> None:
        self._board_canvas.redraw_route(route)
        self._refresh_player_panel()
        self._refresh_status()

    def on_destination_tickets_drawn(
        self, player: Player, kept: List[DestinationTicket],
    ) -> None:
        self._refresh_player_panel()
        self._refresh_deck_counts()
        self._refresh_status()

    def on_final_round_started(self, last_player: Player) -> None:
        messagebox.showinfo(
            "Final Round",
            f"{last_player.name} has ≤ 2 trains left!\n"
            "Each other player gets one more turn.",
            parent=self._root,
        )
        self._refresh_status()

    def on_game_over(self, winner: Player, scores: dict) -> None:
        self._status_label.config(text="Game Over!")
        self._phase_label.config(text="GAME OVER")

        # build final scoreboard
        lines = ["══════  FINAL SCORES  ══════\n"]
        for p, s in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            marker = " 👑" if p is winner else ""
            lines.append(f"{p.name}: {s} pts{marker}")

        # longest path info
        scorer = self._game.scorer
        lp_winners = scorer.assign_longest_path_bonus(self._game.players)
        if lp_winners:
            names = ", ".join(p.name for p in lp_winners)
            lines.append(f"\nLongest Path Bonus → {names}")

        lines.append(f"\n🏆  Winner: {winner.name}!")
        messagebox.showinfo("Game Over", "\n".join(lines), parent=self._root)

    # ══════════════════════════════════════════════════════════════
    #  Main loop
    # ══════════════════════════════════════════════════════════════

    def run(self) -> None:
        """Enter the tkinter main loop."""
        self._root.mainloop()
