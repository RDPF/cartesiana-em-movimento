import tkinter as tk
from tkinter import font as tkfont, ttk

DEFAULT_PALETTE = {
    "ui_bg": "#eef3f7",
    "panel_bg": "#ffffff",
    "canvas_bg": "#f7fafc",
    "grid": "#d8e1e8",
    "axis": "#36566f",
    "text": "#102a43",
    "text_inverse": "#ffffff",
    "cursor": "#d87528",
    "cursor_text": "#8a4b08",
    "success": "#2d7a45",
    "danger": "#b33a3a",
    "accent": "#2d78b7",
    "secondary": "#5d7f9d",
    "muted": "#66788a",
    "trail": "#607f9e",
    "goal": "#2f7d3e",
    "start": "#a56700",
    "planned": "#7c4b96",
    "robot": "#5579a6",
    "robot_outline": "#27445f",
    "radar": "#d3dde4",
    "zone": "#5684a3",
}

HIGH_CONTRAST_PALETTE = {
    "ui_bg": "#000000",
    "panel_bg": "#000000",
    "canvas_bg": "#000000",
    "grid": "#777777",
    "axis": "#ffffff",
    "text": "#ffffff",
    "text_inverse": "#000000",
    "cursor": "#ffd400",
    "cursor_text": "#ffd400",
    "success": "#57ff57",
    "danger": "#ff7373",
    "accent": "#5fd7ff",
    "secondary": "#e5e5e5",
    "muted": "#d0d0d0",
    "trail": "#5fd7ff",
    "goal": "#57ff57",
    "start": "#ffd400",
    "planned": "#ff8cff",
    "robot": "#5fd7ff",
    "robot_outline": "#ffffff",
    "radar": "#777777",
    "zone": "#ffffff",
}


class ThemeManager:
    """Tema, alto contraste e escala tipográfica aplicados em tempo real."""

    _FONT_SPECS = {
        "title": (24, "bold"),
        "section": (18, "bold"),
        "card": (14, "bold"),
        "prompt": (13, "bold"),
        "message": (12, "bold"),
        "body": (11, "normal"),
        "body_bold": (11, "bold"),
        "small": (10, "normal"),
        "small_bold": (10, "bold"),
        "tiny": (9, "normal"),
        "tiny_bold": (9, "bold"),
        "micro": (8, "normal"),
        "micro_bold": (8, "bold"),
        "mono": (10, "normal"),
    }

    def __init__(self, root):
        self.root = root
        self.factor = 1.0
        self.high_contrast = False
        self.style = ttk.Style(root)
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")
        self._fonts = {}
        for role, (size, weight) in self._FONT_SPECS.items():
            family = "TkFixedFont" if role == "mono" else "TkDefaultFont"
            actual_family = tkfont.nametofont(family).actual("family")
            self._fonts[role] = tkfont.Font(
                root=root,
                name=f"Cartesiana_{role}",
                family=actual_family,
                size=size,
                weight=weight,
            )
        self.apply()

    @property
    def palette(self):
        return HIGH_CONTRAST_PALETTE if self.high_contrast else DEFAULT_PALETTE

    def font(self, role):
        return self._fonts.get(role, self._fonts["body"])

    def scale(self, value):
        return max(1, int(round(float(value) * self.factor)))

    def set_scale(self, factor):
        self.factor = max(0.8, min(2.0, float(factor)))
        for role, (base_size, weight) in self._FONT_SPECS.items():
            self._fonts[role].configure(size=max(7, int(round(base_size * self.factor))), weight=weight)
        self.apply()

    def set_high_contrast(self, enabled):
        self.high_contrast = bool(enabled)
        self.apply()

    def apply(self):
        p = self.palette
        try:
            self.root.configure(bg=p["ui_bg"])
        except tk.TclError:
            return

        # Global ttk styling so text/control contrast changes together with canvases.
        self.style.configure(".", font=self.font("body"))
        self.style.configure("TFrame", background=p["ui_bg"])
        self.style.configure("TLabel", background=p["ui_bg"], foreground=p["text"], font=self.font("body"))
        self.style.configure("TLabelframe", background=p["ui_bg"], foreground=p["text"])
        self.style.configure("TLabelframe.Label", background=p["ui_bg"], foreground=p["text"], font=self.font("body_bold"))
        self.style.configure("TCheckbutton", background=p["ui_bg"], foreground=p["text"], font=self.font("body"))
        self.style.map(
            "TCheckbutton",
            background=[("active", p["ui_bg"])],
            foreground=[("disabled", p["muted"]), ("active", p["text"])],
        )
        self.style.configure("TButton", font=self.font("body_bold"), padding=(8, 5))
        self.style.configure(
            "TCombobox",
            fieldbackground=p["panel_bg"],
            background=p["panel_bg"],
            foreground=p["text"],
            arrowcolor=p["text"],
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", p["panel_bg"])],
            foreground=[("readonly", p["text"])],
            selectbackground=[("readonly", p["accent"])],
            selectforeground=[("readonly", p["text_inverse"])],
        )
        self.style.configure(
            "Treeview",
            background=p["panel_bg"],
            fieldbackground=p["panel_bg"],
            foreground=p["text"],
            font=self.font("body"),
        )
        self.style.configure("Treeview.Heading", font=self.font("body_bold"))
        self.style.map(
            "Treeview",
            background=[("selected", p["accent"])],
            foreground=[("selected", p["text_inverse"])],
        )
