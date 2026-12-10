import random

from core.models import Challenge
from .common import GridPlugin, cartesian_bncc_meta


class AirPlugin(GridPlugin):
    id = "air"
    title = "Controle Aéreo"
    description = "Use posição e deslocamento para calcular a nova coordenada de uma aeronave."
    years = ("6º ano", "7º ano")

    def _make_move(self, start):
        for _ in range(500):
            if self.ctx.cartesian.year == "6º ano":
                dx = random.choice((-3, -2, -1, 1, 2, 3))
                dy = random.choice((-3, -2, -1, 1, 2, 3))
            else:
                dx = random.randint(-5, 5)
                dy = random.randint(-5, 5)
                if dx == 0 and dy == 0:
                    continue
            goal = (start[0] + dx, start[1] + dy)
            if self.ctx.cartesian.valid(goal):
                return (dx, dy), goal
        raise RuntimeError("não foi possível gerar deslocamento válido")

    def new_round(self):
        labels = self.ctx.cartesian.labels_x
        candidates = [(x, y) for x in labels for y in labels if (x, y) != (0, 0)]
        starts = random.sample(candidates, 3)
        self.aircraft = []
        for i, start in enumerate(starts):
            delta, goal = self._make_move(start)
            self.aircraft.append({"name": chr(65 + i), "pos": start, "goal": goal, "delta": delta})
        self.active = random.randrange(3)
        active = self.aircraft[self.active]
        dx, dy = active["delta"]
        if self.ctx.cartesian.year == "6º ano":
            horizontal = f"{abs(dx)} para {'direita' if dx > 0 else 'esquerda'}"
            vertical = f"{abs(dy)} para {'cima' if dy > 0 else 'baixo'}"
            prompt = f"Aeronave {active['name']} está em {active['pos']}. Desloque {horizontal} e {vertical}. Marque a nova posição."
        else:
            prompt = f"Aeronave {active['name']} está em {active['pos']} e recebe Δ=({dx:+d}, {dy:+d}). Calcule e marque a nova posição."
        self.ctx.rounds.start(
            Challenge(
                prompt,
                active["goal"],
                {**cartesian_bncc_meta(self.ctx.cartesian.year), "delta": active["delta"]},
            )
        )
        self.cursor = (0, 0)
        self.message.set("Calcule o destino a partir da posição e do deslocamento.")
        self.draw()
        self.ctx.ui.update_status()

    def handle_selection(self, value, source):
        active = self.aircraft[self.active]
        goal = active["goal"]
        correct = value == goal
        self.ctx.submit(
            self.id,
            value,
            correct,
            source,
            target=goal,
            finish=correct,
            aircraft=active["name"],
            delta=active["delta"],
        )
        if correct:
            old = active["pos"]
            active["pos"] = goal
            self.message.set(f"Rota autorizada: {old} → {goal}.")
        else:
            self.message.set(self.feedback_for_point(value, goal))
        self.draw()

    def draw(self):
        if not hasattr(self, "canvas"):
            return
        self.draw_grid()
        self.draw_prompt()
        colors = self.colors()
        x0, y0, x1, y1 = self.rect
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        radius = min(x1 - x0, y1 - y0)
        for ratio in (0.18, 0.34, 0.49):
            r = radius * ratio
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=colors["radar"])
        for i, aircraft in enumerate(getattr(self, "aircraft", [])):
            x, y = self.ctx.cartesian.coord_to_px(*aircraft["pos"], self.rect)
            fill = colors["cursor"] if i == self.active else colors["secondary"]
            dx = self.scale(10)
            dy = self.scale(13)
            self.canvas.create_polygon(x, y - dy, x - dx, y + self.scale(9), x, y + self.scale(5), x + dx, y + self.scale(9), fill=fill, outline="")
            self.canvas.create_text(
                x + self.scale(18),
                y - self.scale(12),
                text=f"{aircraft['name']} {aircraft['pos']}",
                font=self.font("micro_bold" if i == self.active else "micro"),
                fill=colors["text"],
            )
        self.draw_cursor()
