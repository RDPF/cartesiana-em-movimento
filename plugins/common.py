import tkinter as tk
from tkinter import ttk

from core.plugin import GamePlugin


def cartesian_bncc_meta(year):
    """BNCC metadata without falsely assigning EF07MA03 to 2-D activities."""
    meta = {"bncc": "EF06MA16"}
    if year == "7º ano":
        meta["bncc_context"] = "retomada/consolidação de habilidade do 6º ano"
    return meta


class GridPlugin(GamePlugin):
    description = "Atividade no plano cartesiano."

    def colors(self):
        return self.ctx.ui.palette()

    def build(self, parent):
        self.frame = parent
        self.message = tk.StringVar(value="")
        self.message_label = ttk.Label(
            parent,
            textvariable=self.message,
            anchor="center",
            font=self.font("message"),
        )
        self.message_label.pack(fill="x", pady=(4, 0))
        self.canvas = tk.Canvas(parent, bg=self.colors()["canvas_bg"], highlightthickness=0, takefocus=True)
        self.canvas.pack(fill="both", expand=True)
        self.cursor = (0, 0)
        self.rect = (80, 60, 600, 580)
        self._last_gesture_cursor = None
        self._bind_canvas()

    def _bind_canvas(self):
        self.bind(self.canvas, "<Configure>", lambda _e: self.draw())
        self.bind(self.canvas, "<Motion>", self.mouse_move)
        self.bind(self.canvas, "<Button-1>", self.mouse_click)
        self.bind(self.canvas, "<Left>", lambda e: self.keymove(-1, 0, e))
        self.bind(self.canvas, "<Right>", lambda e: self.keymove(1, 0, e))
        self.bind(self.canvas, "<Up>", lambda e: self.keymove(0, 1, e))
        self.bind(self.canvas, "<Down>", lambda e: self.keymove(0, -1, e))
        self.bind(self.canvas, "<Return>", lambda e: self.commit_cursor("keyboard", e))
        self.bind(self.canvas, "<KP_Enter>", lambda e: self.commit_cursor("keyboard", e))
        self.bind(self.canvas, "<space>", lambda e: self.commit_cursor("keyboard", e))

    def focus_input(self):
        try:
            if hasattr(self, "canvas") and self.canvas.winfo_exists():
                self.canvas.focus_set()
        except tk.TclError:
            pass

    def _rect(self):
        w = max(self.scale(420), self.canvas.winfo_width())
        h = max(self.scale(420), self.canvas.winfo_height())
        margin_x = self.scale(72)
        margin_top = self.scale(46)
        side = max(self.scale(140), min(w - self.scale(130), h - self.scale(110)))
        self.rect = (margin_x, margin_top, margin_x + side, margin_top + side)
        return self.rect

    def mouse_move(self, event):
        if self.ctx.gesture.mode != "Mouse":
            return
        q = self.ctx.cartesian.px_to_coord(event.x, event.y, self.rect, strict=True)
        if q is not None and q != self.cursor:
            self.cursor = q
            self.draw()

    def mouse_click(self, event):
        if self.ctx.gesture.mode != "Mouse":
            return "break"
        q = self.ctx.cartesian.px_to_coord(event.x, event.y, self.rect, strict=True)
        if q is None:
            return "break"
        self.cursor = q
        return self.commit_cursor("mouse")

    def keymove(self, dx, dy, _event=None):
        if self.ctx.gesture.mode != "Teclado":
            return None
        q = self.ctx.cartesian.clamp(self.cursor[0] + dx, self.cursor[1] + dy)
        if q != self.cursor:
            self.cursor = q
            self.draw()
        return "break"

    def tick(self):
        if self.ctx.gesture.mode != "Gestos":
            return
        pointer = self.ctx.gesture.pointer
        if pointer is not None:
            q = self.ctx.cartesian.norm_to_coord(*pointer)
            if q != self._last_gesture_cursor:
                self.cursor = q
                self._last_gesture_cursor = q
                self.draw()
            if self.ctx.gesture.consume_confirm():
                self.commit_cursor("gesture")

    def commit_cursor(self, source, _event=None):
        if self.ctx.rounds.state.finished:
            return "break"
        self.handle_selection(tuple(self.cursor), source)
        return "break"

    def handle_selection(self, value, source):
        raise NotImplementedError

    def feedback_for_point(self, value, target):
        dx = target[0] - value[0]
        dy = target[1] - value[1]
        if dx == 0 and dy == 0:
            return "Correto."
        parts = []
        if dx:
            parts.append(f"x: mova {abs(dx)} para {'direita' if dx > 0 else 'esquerda'}")
        else:
            parts.append("x correto")
        if dy:
            parts.append(f"y: mova {abs(dy)} para {'cima' if dy > 0 else 'baixo'}")
        else:
            parts.append("y correto")
        return " • ".join(parts)

    def draw_grid(self):
        c = self.canvas
        colors = self.colors()
        c.configure(bg=colors["canvas_bg"])
        c.delete("all")
        rect = self._rect()
        x0, y0, x1, y1 = rect
        eng = self.ctx.cartesian
        for value in range(eng.lo, eng.hi + 1):
            x, _ = eng.coord_to_px(value, eng.lo, rect)
            _, y = eng.coord_to_px(eng.lo, value, rect)
            c.create_line(x, y0, x, y1, fill=colors["grid"])
            c.create_line(x0, y, x1, y, fill=colors["grid"])
            c.create_text(x, y1 + self.scale(17), text=str(value), font=self.font("tiny"), fill=colors["text"])
            c.create_text(x0 - self.scale(20), y, text=str(value), font=self.font("tiny"), fill=colors["text"])
        ox, oy = eng.coord_to_px(0, 0, rect)
        c.create_line(x0, oy, x1, oy, width=self.scale(2), fill=colors["axis"])
        c.create_line(ox, y0, ox, y1, width=self.scale(2), fill=colors["axis"])
        c.create_text(x1 + self.scale(20), oy, text="x", font=self.font("body_bold"), fill=colors["text"])
        c.create_text(ox, y0 - self.scale(15), text="y", font=self.font("body_bold"), fill=colors["text"])

    def draw_cursor(self):
        if not self.ctx.cartesian.valid(self.cursor):
            return
        colors = self.colors()
        x, y = self.ctx.cartesian.coord_to_px(*self.cursor, self.rect)
        r = self.scale(12)
        self.canvas.create_oval(x - r, y - r, x + r, y + r, outline=colors["cursor"], width=self.scale(3))
        self.canvas.create_text(
            x + self.scale(22),
            y - self.scale(18),
            text=str(self.cursor),
            font=self.font("small_bold"),
            fill=colors["cursor_text"],
        )

    def draw_prompt(self):
        challenge = self.ctx.rounds.state.challenge
        if challenge:
            self.canvas.create_text(
                self.canvas.winfo_width() / 2,
                self.scale(20),
                text=challenge.prompt,
                font=self.font("prompt"),
                fill=self.colors()["text"],
            )

    def draw(self):
        if not hasattr(self, "canvas"):
            return
        self.draw_grid()
        self.draw_prompt()
        self.draw_cursor()
