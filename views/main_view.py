"""Tkinter view layer for the main application window and output window."""

import tkinter as tk
from tkinter import scrolledtext, ttk


class MainView:
    """Build and manage the widgets used by the main GUI."""

    def __init__(self, root: tk.Tk) -> None:
        """Initialize Tk variables, build widgets, and prepare output window."""
        self.root = root
        self.canvas: tk.Canvas | None = None
        self.container_window_id: int | None = None
        self.output_window: tk.Toplevel | None = None
        self.output: scrolledtext.ScrolledText | None = None
        self.last_output_text = ""
        self.auth_vars = {
            "email": tk.StringVar(),
            "register_login": tk.StringVar(),
            "register_password": tk.StringVar(),
            "first_name": tk.StringVar(),
            "last_name": tk.StringVar(),
            "login_login": tk.StringVar(),
            "login_password": tk.StringVar(),
        }
        self.market_vars = {
            "city": tk.StringVar(),
            "state": tk.StringVar(),
            "zip_code": tk.StringVar(),
            "name": tk.StringVar(),
            "page": tk.StringVar(value="1"),
            "size": tk.StringVar(value="10"),
            "sort": tk.StringVar(value="name"),
            "order": tk.StringVar(value="asc"),
            "market_id": tk.StringVar(),
        }
        self.review_vars = {
            "market_id": tk.StringVar(),
            "rating": tk.StringVar(value="5"),
            "text": tk.StringVar(),
            "review_id": tk.StringVar(),
        }

        self._build()
        self._ensure_output_window()

    def _build(self) -> None:
        """Build the scrollable main window layout."""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        outer_frame = ttk.Frame(self.root)
        outer_frame.grid(row=0, column=0, sticky="nsew")
        outer_frame.columnconfigure(0, weight=1)
        outer_frame.rowconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(outer_frame, orient="vertical")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.canvas = tk.Canvas(
            outer_frame,
            highlightthickness=0,
            yscrollcommand=scrollbar.set,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.canvas.yview)

        container = ttk.Frame(self.canvas, padding=16)
        container.columnconfigure(0, weight=1)
        self.container_window_id = self.canvas.create_window(
            (0, 0),
            window=container,
            anchor="nw",
        )
        container.bind("<Configure>", self._on_container_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

        title = ttk.Label(
            container,
            text="Farmers Markets",
            font=("Arial", 20, "bold"),
        )
        title.grid(row=0, column=0, sticky="w")

        self.auth_status_label = ttk.Label(container, text="Not logged in")
        self.auth_status_label.grid(row=1, column=0, sticky="w", pady=(4, 8))

        self.feedback_label = tk.Label(container, text="", anchor="w", fg="#0f5132")
        self.feedback_label.grid(row=2, column=0, sticky="we", pady=(0, 12))

        self._build_auth_frame(container).grid(row=3, column=0, sticky="we", pady=(0, 12))
        self._build_market_frame(container).grid(row=4, column=0, sticky="we", pady=(0, 12))
        self._build_review_frame(container).grid(row=5, column=0, sticky="we", pady=(0, 12))
        self._build_output_controls(container).grid(row=6, column=0, sticky="we")

    def _build_auth_frame(self, parent: ttk.Frame) -> ttk.LabelFrame:
        """Create the authorization section with registration and login fields."""
        frame = ttk.LabelFrame(parent, text="Authorization", padding=12)
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(3, weight=1)

        ttk.Label(frame, text="Email").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.auth_vars["email"]).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="First name").grid(
            row=0, column=2, sticky="w", padx=(12, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.auth_vars["first_name"]).grid(
            row=0, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Register login").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.auth_vars["register_login"]).grid(
            row=1, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Last name").grid(
            row=1, column=2, sticky="w", padx=(12, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.auth_vars["last_name"]).grid(
            row=1, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Register password").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.auth_vars["register_password"], show="*").grid(
            row=2, column=1, sticky="ew", pady=4
        )
        self.register_button = ttk.Button(frame, text="Register")
        self.register_button.grid(row=2, column=3, sticky="e", pady=4)

        ttk.Separator(frame, orient="horizontal").grid(
            row=3, column=0, columnspan=4, sticky="ew", pady=8
        )

        ttk.Label(frame, text="Login").grid(row=4, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.auth_vars["login_login"]).grid(
            row=4, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Password").grid(
            row=4, column=2, sticky="w", padx=(12, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.auth_vars["login_password"], show="*").grid(
            row=4, column=3, sticky="ew", pady=4
        )

        button_row = ttk.Frame(frame)
        button_row.grid(row=5, column=0, columnspan=4, sticky="e", pady=(8, 0))
        self.login_button = ttk.Button(button_row, text="Login")
        self.login_button.pack(side="left", padx=(0, 8))
        self.logout_button = ttk.Button(button_row, text="Logout")
        self.logout_button.pack(side="left")

        return frame

    def _build_market_frame(self, parent: ttk.Frame) -> ttk.LabelFrame:
        """Create the market browsing and search controls."""
        frame = ttk.LabelFrame(parent, text="Markets", padding=12)
        for column in range(4):
            frame.columnconfigure(column, weight=1)

        ttk.Label(frame, text="City").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["city"]).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="State").grid(row=0, column=2, sticky="w", padx=(12, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["state"]).grid(
            row=0, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="ZIP").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["zip_code"]).grid(
            row=1, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Name").grid(row=1, column=2, sticky="w", padx=(12, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["name"]).grid(
            row=1, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Page").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["page"]).grid(
            row=2, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Size").grid(row=2, column=2, sticky="w", padx=(12, 8), pady=4)
        ttk.Entry(frame, textvariable=self.market_vars["size"]).grid(
            row=2, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Sort").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            frame,
            textvariable=self.market_vars["sort"],
            values=("name", "city", "state"),
            state="readonly",
        ).grid(row=3, column=1, sticky="ew", pady=4)
        ttk.Label(frame, text="Order").grid(
            row=3, column=2, sticky="w", padx=(12, 8), pady=4
        )
        ttk.Combobox(
            frame,
            textvariable=self.market_vars["order"],
            values=("asc", "desc"),
            state="readonly",
        ).grid(row=3, column=3, sticky="ew", pady=4)

        ttk.Label(frame, text="Market id").grid(
            row=4, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.market_vars["market_id"]).grid(
            row=4, column=1, sticky="ew", pady=4
        )

        button_row = ttk.Frame(frame)
        button_row.grid(row=5, column=0, columnspan=4, sticky="e", pady=(8, 0))
        self.list_button = ttk.Button(button_row, text="List markets")
        self.list_button.pack(side="left", padx=(0, 8))
        self.search_button = ttk.Button(button_row, text="Search")
        self.search_button.pack(side="left", padx=(0, 8))
        self.show_button = ttk.Button(button_row, text="Show market")
        self.show_button.pack(side="left")

        return frame

    def _build_review_frame(self, parent: ttk.Frame) -> ttk.LabelFrame:
        """Create the review listing and editing controls."""
        frame = ttk.LabelFrame(parent, text="Reviews", padding=12)
        for column in range(4):
            frame.columnconfigure(column, weight=1)

        ttk.Label(frame, text="Market id").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.review_vars["market_id"]).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Label(frame, text="Rating").grid(
            row=0, column=2, sticky="w", padx=(12, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.review_vars["rating"]).grid(
            row=0, column=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Text").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(frame, textvariable=self.review_vars["text"]).grid(
            row=1, column=1, columnspan=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Review id").grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=4
        )
        ttk.Entry(frame, textvariable=self.review_vars["review_id"]).grid(
            row=2, column=1, sticky="ew", pady=4
        )

        button_row = ttk.Frame(frame)
        button_row.grid(row=3, column=0, columnspan=4, sticky="e", pady=(8, 0))
        self.review_list_button = ttk.Button(button_row, text="Show reviews")
        self.review_list_button.pack(side="left", padx=(0, 8))
        self.review_add_button = ttk.Button(button_row, text="Add review")
        self.review_add_button.pack(side="left", padx=(0, 8))
        self.review_delete_button = ttk.Button(button_row, text="Delete review")
        self.review_delete_button.pack(side="left")

        return frame

    def _build_output_controls(self, parent: ttk.Frame) -> ttk.LabelFrame:
        """Create controls that explain and reopen the separate output window."""
        frame = ttk.LabelFrame(parent, text="Output", padding=12)
        frame.columnconfigure(0, weight=1)

        ttk.Label(
            frame,
            text="Results are shown in a separate window so the main form stays compact.",
        ).grid(row=0, column=0, sticky="w")

        self.open_output_button = ttk.Button(frame, text="Open output window")
        self.open_output_button.grid(row=0, column=1, sticky="e", padx=(12, 0))

        return frame

    def _ensure_output_window(self) -> None:
        """Create the separate output window when it does not exist yet."""
        if self.output_window is not None and self.output_window.winfo_exists():
            return

        self.output_window = tk.Toplevel(self.root)
        self.output_window.title("Output")
        self.output_window.geometry("900x320")
        self.output_window.protocol("WM_DELETE_WINDOW", self._hide_output_window)
        self.output_window.columnconfigure(0, weight=1)
        self.output_window.rowconfigure(0, weight=1)

        output_frame = ttk.Frame(self.output_window, padding=12)
        output_frame.grid(row=0, column=0, sticky="nsew")
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)

        self.output = scrolledtext.ScrolledText(output_frame, wrap="word")
        self.output.grid(row=0, column=0, sticky="nsew")

        if self.last_output_text:
            self.output.insert(tk.END, self.last_output_text)

    def _hide_output_window(self) -> None:
        """Hide the output window instead of destroying it."""
        if self.output_window is not None and self.output_window.winfo_exists():
            self.output_window.withdraw()

    def show_output_window(self) -> None:
        """Show and focus the separate output window."""
        self._ensure_output_window()
        if self.output_window is not None:
            self.output_window.deiconify()
            self.output_window.lift()
            self.output_window.focus_force()

    def _on_container_configure(self, _event) -> None:
        """Update the canvas scroll region when the content height changes."""
        if self.canvas is not None:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event) -> None:
        """Stretch the inner frame to match the visible canvas width."""
        if self.canvas is not None and self.container_window_id is not None:
            self.canvas.itemconfigure(self.container_window_id, width=event.width)

    def _bind_mousewheel(self, _event) -> None:
        """Enable mouse-wheel scrolling while the pointer is over the canvas."""
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)
        self.root.bind_all("<Button-4>", self._on_mousewheel)
        self.root.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event) -> None:
        """Disable temporary global mouse-wheel bindings when leaving the canvas."""
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

    def _on_mousewheel(self, event) -> None:
        """Scroll the form canvas in response to mouse-wheel events."""
        if self.canvas is None:
            return

        if getattr(event, "num", None) == 4:
            self.canvas.yview_scroll(-1, "units")
            return

        if getattr(event, "num", None) == 5:
            self.canvas.yview_scroll(1, "units")
            return

        if event.delta == 0:
            return

        direction = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(direction, "units")

    def set_auth_status(self, login: str | None) -> None:
        """Update the authentication status label."""
        if login is None:
            self.auth_status_label.config(text="Not logged in")
        else:
            self.auth_status_label.config(text=f"Logged in as: {login}")

    def set_feedback(self, message: str, *, is_error: bool = False) -> None:
        """Display success or error feedback in the main window."""
        color = "#842029" if is_error else "#0f5132"
        self.feedback_label.config(text=message, foreground=color)

    def set_output(self, text: str) -> None:
        """Replace the text shown in the separate output window."""
        self.last_output_text = text
        self._ensure_output_window()

        if self.output is not None:
            self.output.delete("1.0", tk.END)
            self.output.insert(tk.END, text)

        self.show_output_window()
