import random
import tkinter as tk
from tkinter import ttk

from core.models import Challenge
from core.plugin import GamePlugin


class IntegerLinePlugin(GamePlugin):
    id = "line1d"
    title = "Reta Numérica"
    description = "Localize, compare e opere números na reta numérica."
    years = ("6º ano", "7º ano")

    @classmethod
    def title_for_year(cls, year):
        return "Reta Numérica" if year == "6º ano" else "Reta dos Inteiros"

    @classmethod
    def description_for_year(cls, year):
        if year == "6º ano":
            return "Localize, compare e opere números naturais na reta."
        return "Localize, compare e opere números inteiros na reta."

    def build(self, parent):
        self.frame = parent
        controls = ttk.Frame(parent)
        controls.pack(fill="x", padx=6, pady=4)
        ttk.Label(controls, text="Atividade:").pack(side="left")
        self.mode = tk.StringVar(value=self._mode_values()[0])
        self.mode_box = ttk.Combobox(
            controls,
            textvariable=self.mode,
            values=self._mode_values(),
            state="readonly",
            width=22,
        )
        self.mode_box.pack(side="left", padx=6)
        self.mode_box.bind("<<ComboboxSelected>>", lambda _e: self.ctx.ui.new_round())
        self.message = tk.StringVar(value="")
        ttk.Label(parent, textvariable=self.message, font=self.font("message"), anchor="center").pack(fill="x")
        self.canvas = tk.Canvas(parent, bg=self.ctx.ui.palette()["canvas_bg"], highlightthickness=0, takefocus=True)
        self.canvas.pack(fill="both", expand=True)
        self.cursor = self._bounds()[0]
        self.bind(self.canvas, "<Configure>", lambda _e: self.draw())
        self.bind(self.canvas, "<Motion>", self.motion)
        self.bind(self.canvas, "<Button-1>", self.mouse_click)
        self.bind(self.canvas, "<Left>", lambda e: self.key(-1, e))
        self.bind(self.canvas, "<Right>", lambda e: self.key(1, e))
        self.bind(self.canvas, "<Return>", lambda e: self.confirm("keyboard", e))
        self.bind(self.canvas, "<KP_Enter>", lambda e: self.confirm("keyboard", e))
        self.bind(self.canvas, "<space>", lambda e: self.confirm("keyboard", e))
        self._last_gesture_cursor = None

    def _bounds(self):
        return (0, 10) if self.ctx.cartesian.year == "6º ano" else (-10, 10)

    def _mode_values(self):
        first = "Números e reta" if self.ctx.cartesian.year == "6º ano" else "Inteiros e reta"
        return (first, "Adição e subtração")

    def _configure_modes(self):
        values = self._mode_values()
        self.mode_box["values"] = values
        if self.mode.get() not in values:
            self.mode.set(values[0])

    def focus_input(self):
        try:
            if self.canvas.winfo_exists():
                self.canvas.focus_set()
        except tk.TclError:
            pass

    def new_round(self):
        self._configure_modes()
        lo, hi = self._bounds()
        self.start_value = None
        self.delta = None
        first_mode = self.mode.get() in ("Números e reta", "Inteiros e reta")

        if first_mode:
            if random.choice((True, False)):
                options = [i for i in range(lo, hi + 1) if i != self.ctx.rounds.last_target]
                target = random.choice(options)
                prompt = f"Localize o número {target} na reta."
            else:
                a, b = random.sample(range(lo, hi + 1), 2)
                target = max(a, b)
                prompt = f"Qual é o maior: {a} ou {b}? Marque-o na reta."
        else:
            if self.ctx.cartesian.year == "6º ano":
                while True:
                    a = random.randint(0, 10)
                    delta = random.randint(-7, 7)
                    if delta and 0 <= a + delta <= 10:
                        break
            else:
                while True:
                    a = random.randint(-8, 8)
                    delta = random.randint(-7, 7)
                    if delta and -10 <= a + delta <= 10:
                        break
            self.start_value = a
            self.delta = delta
            target = a + delta
            sign = "+" if delta > 0 else "−"
            prompt = f"Parta de {a}. Calcule {a} {sign} {abs(delta)} e marque onde chega."

        if self.ctx.cartesian.year == "7º ano":
            bncc = "EF07MA03"
        elif first_mode:
            bncc = "EF06MA01"
        else:
            bncc = "EF06MA03"
        self.ctx.rounds.start(Challenge(prompt, target, {"bncc": bncc, "mode": self.mode.get()}))
        self.cursor = lo
        self._last_gesture_cursor = None
        self.message.set("Mova até a resposta e confirme.")
        self.draw()
        self.ctx.ui.update_status()

    def pos(self, number):
        lo, hi = self._bounds()
        width = max(self.scale(300), self.canvas.winfo_width())
        margin = self.scale(70)
        return margin + (number - lo) / max(1, hi - lo) * (width - 2 * margin)

    def in_line_region(self, x):
        width = self.canvas.winfo_width()
        margin = self.scale(70)
        return margin <= x <= width - margin

    def motion(self, event):
        if self.ctx.gesture.mode != "Mouse" or not self.in_line_region(event.x):
            return
        lo, hi = self._bounds()
        width = self.canvas.winfo_width()
        margin = self.scale(70)
        value = round(lo + (event.x - margin) / max(1, width - 2 * margin) * (hi - lo))
        self.cursor = max(lo, min(hi, value))
        self.draw()

    def mouse_click(self, event):
        if self.ctx.gesture.mode != "Mouse" or not self.in_line_region(event.x):
            return "break"
        self.motion(event)
        return self.confirm("mouse")

    def key(self, delta, _event=None):
        if self.ctx.gesture.mode != "Teclado":
            return None
        lo, hi = self._bounds()
        self.cursor = max(lo, min(hi, self.cursor + delta))
        self.draw()
        return "break"

    def tick(self):
        if self.ctx.gesture.mode != "Gestos":
            return
        pointer = self.ctx.gesture.pointer
        if pointer:
            lo, hi = self._bounds()
            value = round(lo + pointer[0] * (hi - lo))
            value = max(lo, min(hi, value))
            if value != self._last_gesture_cursor:
                self.cursor = value
                self._last_gesture_cursor = value
                self.draw()
            if self.ctx.gesture.consume_confirm():
                self.confirm("gesture")

    def confirm(self, source, _event=None):
        state = self.ctx.rounds.state
        if not state.challenge or state.finished:
            return "break"
        correct = self.cursor == state.challenge.target
        self.ctx.submit(self.id, self.cursor, correct, source, finish=correct)
        if correct:
            self.message.set(f"Correto: {self.cursor}.")
        else:
            relation = "à esquerda" if self.cursor < state.challenge.target else "à direita"
            self.message.set(f"{self.cursor} está {relation} da resposta procurada.")
        self.draw()
        return "break"

    def draw(self):
        if not hasattr(self, "canvas"):
            return
        lo, hi = self._bounds()
        colors = self.ctx.ui.palette()
        c = self.canvas
        c.configure(bg=colors["canvas_bg"])
        c.delete("all")
        width = max(self.scale(300), c.winfo_width())
        height = max(self.scale(240), c.winfo_height())
        margin = self.scale(70)
        y = height // 2
        arrow = "last" if self.ctx.cartesian.year == "6º ano" else "both"
        c.create_line(margin, y, width - margin, y, width=self.scale(3), arrow=arrow, fill=colors["axis"])
        for number in range(lo, hi + 1):
            x = self.pos(number)
            major = number % 5 == 0
            half = self.scale(14 if major else 9)
            c.create_line(x, y - half, x, y + half, fill=colors["axis"])
            c.create_text(
                x,
                y + self.scale(27),
                text=str(number),
                font=self.font("small_bold" if major else "small"),
                fill=colors["text"],
            )
        if self.start_value is not None:
            x = self.pos(self.start_value)
            r = self.scale(8)
            c.create_oval(x - r, y - r, x + r, y + r, fill=colors["accent"], outline="")
            c.create_text(
                x,
                y - self.scale(28),
                text=f"partida {self.start_value}",
                font=self.font("tiny_bold"),
                fill=colors["text"],
            )
        x = self.pos(self.cursor)
        r = self.scale(13)
        c.create_oval(x - r, y - r, x + r, y + r, outline=colors["cursor"], width=self.scale(3))
        c.create_text(x, y - self.scale(48), text=str(self.cursor), font=self.font("prompt"), fill=colors["cursor_text"])
        state = self.ctx.rounds.state
        if state.challenge:
            c.create_text(width / 2, self.scale(40), text=state.challenge.prompt, font=self.font("prompt"), fill=colors["text"])
