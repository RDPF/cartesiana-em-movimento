import random
import tkinter as tk
from tkinter import ttk

from core.models import Challenge
from .common import GridPlugin, cartesian_bncc_meta


class RobotPlugin(GridPlugin):
    id = "robot"
    title = "Robô no Plano"
    description = "Monte um algoritmo de movimentos para levar o robô até uma coordenada-alvo."
    years = ("6º ano", "7º ano")

    def build(self, parent):
        self.frame = parent
        self.message = tk.StringVar(value="")
        ttk.Label(parent, textvariable=self.message, anchor="center", font=self.font("message")).pack(fill="x", pady=(4, 0))
        body = ttk.Frame(parent)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(left, bg=self.colors()["canvas_bg"], highlightthickness=0, takefocus=True)
        self.canvas.pack(fill="both", expand=True)
        self.cursor = (0, 0)
        self.rect = (80, 60, 600, 580)
        self._last_gesture_cursor = None
        self._bind_canvas()

        side = ttk.LabelFrame(body, text="Programa do robô", padding=8)
        side.pack(side="right", fill="y", padx=(8, 0))
        self.program = tk.Listbox(side, width=24, height=14, font=self.font("mono"), takefocus=False)
        self.program.pack(fill="both", expand=True)
        pad = ttk.Frame(side)
        pad.pack(pady=6)
        ttk.Button(pad, text="↑", width=4, command=lambda: self.add(0, 1)).grid(row=0, column=1)
        ttk.Button(pad, text="←", width=4, command=lambda: self.add(-1, 0)).grid(row=1, column=0)
        ttk.Button(pad, text="↓", width=4, command=lambda: self.add(0, -1)).grid(row=1, column=1)
        ttk.Button(pad, text="→", width=4, command=lambda: self.add(1, 0)).grid(row=1, column=2)
        ttk.Button(side, text="Desfazer", command=self.undo).pack(fill="x", pady=2)
        ttk.Button(side, text="Limpar", command=self.clear_program).pack(fill="x", pady=2)
        ttk.Button(side, text="EXECUTAR", command=lambda: self.execute("button")).pack(fill="x", pady=(8, 2))
        ttk.Label(
            side,
            text="Teclado: setas montam • Enter executa\nGestos: aponte para mover • punho sobre a posição planejada executa",
            justify="center",
            wraplength=self.scale(240),
            font=self.font("small"),
        ).pack(fill="x", pady=(8, 0))

    def new_round(self):
        if self.ctx.cartesian.year == "6º ano":
            self.start = (random.randint(0, 4), random.randint(0, 4))
            self.goal = (random.randint(5, 10), random.randint(5, 10))
        else:
            while True:
                self.start = (random.randint(-5, 5), random.randint(-5, 5))
                self.goal = (random.randint(-5, 5), random.randint(-5, 5))
                if self.start != self.goal:
                    break
        self.commands = []
        self.robot = self.start
        self.trail = [self.start]
        self.ctx.rounds.start(
            Challenge(
                f"Leve o robô de {self.start} até {self.goal} montando uma sequência de comandos.",
                self.goal,
                cartesian_bncc_meta(self.ctx.cartesian.year),
            )
        )
        self.cursor = self.start
        self._last_gesture_cursor = None
        self.message.set("Monte o programa. Teclado: Enter executa. Gestos: confirme sobre a posição planejada para executar.")
        self.refresh_program()
        self.draw()
        self.ctx.ui.update_status()

    def planned_position(self):
        x, y = self.start
        for dx, dy in self.commands:
            x += dx
            y += dy
        return (x, y)

    def add(self, dx, dy):
        q = self.planned_position()
        target = (q[0] + dx, q[1] + dy)
        if not self.ctx.cartesian.valid(target):
            self.message.set("Esse comando sairia do plano.")
            return
        self.commands.append((dx, dy))
        self.cursor = target
        self.refresh_program()
        self.draw()

    def undo(self):
        if self.commands:
            self.commands.pop()
        self.cursor = self.planned_position()
        self.refresh_program()
        self.draw()

    def clear_program(self):
        self.commands.clear()
        self.cursor = self.start
        self.refresh_program()
        self.draw()

    def refresh_program(self):
        if not hasattr(self, "program"):
            return
        colors = self.colors()
        self.program.configure(
            bg=colors["panel_bg"],
            fg=colors["text"],
            selectbackground=colors["accent"],
            selectforeground=colors["text_inverse"],
            font=self.font("mono"),
        )
        names = {(1, 0): "DIREITA", (-1, 0): "ESQUERDA", (0, 1): "CIMA", (0, -1): "BAIXO"}
        self.program.delete(0, "end")
        for i, command in enumerate(self.commands, 1):
            self.program.insert("end", f"{i:02d}  {names[command]}")

    def handle_selection(self, value, source):
        p = self.planned_position()
        if source == "gesture" and value == p:
            self.execute("gesture")
            return
        dx = value[0] - p[0]
        dy = value[1] - p[1]
        if dx == 0 and dy == 0:
            if source == "mouse":
                self.message.set("A posição planejada está selecionada. Use EXECUTAR para rodar o programa.")
            return
        if abs(dx) >= abs(dy):
            self.add(1 if dx > 0 else -1, 0)
        else:
            self.add(0, 1 if dy > 0 else -1)

    def keymove(self, dx, dy, _event=None):
        if self.ctx.gesture.mode != "Teclado":
            return None
        self.add(dx, dy)
        return "break"

    def commit_cursor(self, source, _event=None):
        if self.ctx.rounds.state.finished:
            return "break"
        if source == "keyboard":
            self.execute("keyboard")
        else:
            self.handle_selection(tuple(self.cursor), source)
        return "break"

    def execute(self, source="program"):
        if self.ctx.rounds.state.finished:
            return
        if not self.commands:
            self.message.set("Inclua ao menos um comando antes de executar.")
            return
        x, y = self.start
        self.trail = [self.start]
        for dx, dy in self.commands:
            x += dx
            y += dy
            self.trail.append((x, y))
        self.robot = (x, y)
        correct = self.robot == self.goal
        self.ctx.submit(self.id, self.robot, correct, source, target=self.goal, finish=correct, commands=len(self.commands))
        if correct:
            self.message.set("Missão cumprida: algoritmo levou o robô ao alvo.")
        else:
            self.message.set(f"O robô terminou em {self.robot}. {self.feedback_for_point(self.robot, self.goal)}")
        self.draw()

    def draw(self):
        if not hasattr(self, "canvas"):
            return
        self.draw_grid()
        self.draw_prompt()
        colors = self.colors()
        self.refresh_program()
        if getattr(self, "trail", None):
            pixels = [self.ctx.cartesian.coord_to_px(*p, self.rect) for p in self.trail]
            if len(pixels) > 1:
                self.canvas.create_line(*[z for p in pixels for z in p], width=self.scale(4), fill=colors["trail"])
        if hasattr(self, "start"):
            sx, sy = self.ctx.cartesian.coord_to_px(*self.start, self.rect)
            gx, gy = self.ctx.cartesian.coord_to_px(*self.goal, self.rect)
            rs = self.scale(9)
            rg = self.scale(11)
            self.canvas.create_rectangle(sx - rs, sy - rs, sx + rs, sy + rs, fill=colors["start"], outline=colors["text"])
            self.canvas.create_text(sx, sy - self.scale(18), text="INÍCIO", font=self.font("micro_bold"), fill=colors["text"])
            self.canvas.create_oval(gx - rg, gy - rg, gx + rg, gy + rg, fill=colors["goal"], outline=colors["text"])
            self.canvas.create_text(gx, gy - self.scale(21), text="ALVO", font=self.font("micro_bold"), fill=colors["text"])
            pp = self.planned_position()
            px, py = self.ctx.cartesian.coord_to_px(*pp, self.rect)
            rp = self.scale(7)
            self.canvas.create_oval(px - rp, py - rp, px + rp, py + rp, outline=colors["planned"], width=self.scale(2))
            rx, ry = self.ctx.cartesian.coord_to_px(*getattr(self, "robot", self.start), self.rect)
            rw, rh = self.scale(12), self.scale(9)
            self.canvas.create_rectangle(rx - rw, ry - rh, rx + rw, ry + rh, fill=colors["robot"], outline=colors["robot_outline"], width=self.scale(2))
        self.draw_cursor()
