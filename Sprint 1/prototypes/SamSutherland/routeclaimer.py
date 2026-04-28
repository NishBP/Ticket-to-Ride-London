import tkinter as tk
from tkinter import messagebox


class TicketToRideApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ticket to Ride - Route Claimer")
        self.root.geometry("560x500")
        self.root.resizable(False, False)

        # Styling
        self.bg_color = "#f4f1ea"
        self.font_main = ("Arial", 11)
        self.font_title = ("Arial", 18, "bold")
        self.font_small = ("Arial", 10)

        self.root.configure(bg=self.bg_color)

        # Starting train tokens
        self.starting_tokens = 20
        self.train_tokens = self.starting_tokens

        # Sample routes: city1, city2, length, color, claimed
        self.routes = [
            {"cities": "Vancouver → Calgary", "length": 3, "color": "Gray", "claimed": False},
            {"cities": "Seattle → Helena", "length": 6, "color": "Yellow", "claimed": False},
            {"cities": "Denver → Kansas City", "length": 4, "color": "Black", "claimed": False},
            {"cities": "Chicago → Pittsburgh", "length": 3, "color": "Orange", "claimed": False},
            {"cities": "New York → Washington", "length": 2, "color": "Black", "claimed": False},
            {"cities": "Atlanta → Miami", "length": 5, "color": "Blue", "claimed": False},
            {"cities": "Los Angeles → Las Vegas", "length": 2, "color": "Gray", "claimed": False},
        ]

        # Title
        self.title_label = tk.Label(
            root,
            text="Ticket to Ride Route Claimer",
            font=self.font_title,
            bg=self.bg_color,
            fg="#222222"
        )
        self.title_label.pack(pady=12)

        # Token display
        self.tokens_label = tk.Label(
            root,
            text=f"Train Tokens Remaining: {self.train_tokens}",
            font=("Arial", 13, "bold"),
            bg=self.bg_color,
            fg="#333333"
        )
        self.tokens_label.pack(pady=5)

        # Info label
        self.info_label = tk.Label(
            root,
            text="Select a route below and claim it. Route length = token cost.",
            font=self.font_small,
            bg=self.bg_color,
            fg="#555555"
        )
        self.info_label.pack(pady=5)

        # Listbox frame
        self.list_frame = tk.Frame(root, bg=self.bg_color)
        self.list_frame.pack(pady=15)

        self.routes_listbox = tk.Listbox(
            self.list_frame,
            width=60,
            height=14,
            font=self.font_main,
            selectmode=tk.SINGLE,
            bd=2,
            relief=tk.GROOVE
        )
        self.routes_listbox.pack(side=tk.LEFT, padx=(0, 5))

        self.scrollbar = tk.Scrollbar(self.list_frame, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.routes_listbox.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.routes_listbox.yview)

        # Buttons
        self.button_frame = tk.Frame(root, bg=self.bg_color)
        self.button_frame.pack(pady=10)

        self.claim_button = tk.Button(
            self.button_frame,
            text="Claim Route",
            command=self.claim_route,
            bg="#4caf50",
            fg="white",
            font=self.font_main,
            width=16
        )
        self.claim_button.grid(row=0, column=0, padx=8, pady=5)

        self.details_button = tk.Button(
            self.button_frame,
            text="View Route Cost",
            command=self.view_route_cost,
            bg="#2196f3",
            fg="white",
            font=self.font_main,
            width=16
        )
        self.details_button.grid(row=0, column=1, padx=8, pady=5)

        self.reset_button = tk.Button(
            self.button_frame,
            text="Reset Game",
            command=self.reset_game,
            bg="#f44336",
            fg="white",
            font=self.font_main,
            width=16
        )
        self.reset_button.grid(row=1, column=0, columnspan=2, pady=8)

        self.populate_routes()

    def populate_routes(self):
        """Refresh the listbox display from the route data."""
        self.routes_listbox.delete(0, tk.END)

        for route in self.routes:
            status = "CLAIMED" if route["claimed"] else "AVAILABLE"
            display_text = (
                f"{route['cities']} | Length: {route['length']} | "
                f"Color: {route['color']} | {status}"
            )
            self.routes_listbox.insert(tk.END, display_text)

            index = self.routes_listbox.size() - 1
            if route["claimed"]:
                self.routes_listbox.itemconfig(index, fg="gray")
            else:
                self.routes_listbox.itemconfig(index, fg="black")

    def update_tokens_label(self):
        self.tokens_label.config(text=f"Train Tokens Remaining: {self.train_tokens}")

    def get_selected_index(self):
        selected = self.routes_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a route first.")
            return None
        return selected[0]

    def view_route_cost(self):
        index = self.get_selected_index()
        if index is None:
            return

        route = self.routes[index]
        messagebox.showinfo(
            "Route Details",
            f"Route: {route['cities']}\n"
            f"Length: {route['length']}\n"
            f"Color: {route['color']}\n"
            f"Cost to claim: {route['length']} train tokens"
        )

    def claim_route(self):
        index = self.get_selected_index()
        if index is None:
            return

        route = self.routes[index]

        if route["claimed"]:
            messagebox.showinfo("Already Claimed", "That route has already been claimed.")
            return

        cost = route["length"]

        if self.train_tokens < cost:
            messagebox.showerror(
                "Not Enough Tokens",
                f"You need {cost} train tokens to claim this route,\n"
                f"but only have {self.train_tokens} remaining."
            )
            return

        self.train_tokens -= cost
        route["claimed"] = True

        self.update_tokens_label()
        self.populate_routes()

        messagebox.showinfo(
            "Route Claimed",
            f"You claimed {route['cities']} for {cost} train tokens."
        )

        if self.train_tokens == 0:
            messagebox.showinfo("Out of Tokens", "You have used all your train tokens.")

    def reset_game(self):
        confirm = messagebox.askyesno("Reset Game", "Reset all routes and restore train tokens?")
        if not confirm:
            return

        self.train_tokens = self.starting_tokens
        for route in self.routes:
            route["claimed"] = False

        self.update_tokens_label()
        self.populate_routes()


if __name__ == "__main__":
    root = tk.Tk()
    app = TicketToRideApp(root)
    root.mainloop()