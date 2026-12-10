import random
import tkinter as tk
from tkinter import ttk

from core.models import Challenge
from .common import GridPlugin, cartesian_bncc_meta


class PathPlugin(GridPlugin):
    id = "path"
    title = "Caminho Cartesiano"
    description = "Construa pontos, polígonos e transformações geométricas no plano."
    years = ("6º ano", "7º ano")
    # O Caminho é uma atividade de prática contínua: ao acertar, o próximo
    # desafio é gerado automaticamente também em Mouse/Teclado.
    auto_advance = True
    auto_advance_delay_ms = 900
    modes_7 = ("Pares ordenados", "Polígonos × inteiro", "Simetria", "Translação", "Rotação")

    def build(self, parent):
        controls = ttk.Frame(parent)
        controls.pack(fill="x", padx=6, pady=(4, 0))
        ttk.Label(controls, text="Atividade:").pack(side="left")
        self.mode = tk.StringVar(value="Pares ordenados")
        self.mode_box = ttk.Combobox(controls, textvariable=self.mode, state="readonly", width=24)
        self.mode_box.pack(side="left", padx=6)
        self.mode_box.bind("<<ComboboxSelected>>", lambda _e: self.ctx.ui.new_round())
        super().build(parent)
        self._configure_modes()

    def _configure_modes(self):
        values = ("Pares ordenados",) if self.ctx.cartesian.year == "6º ano" else self.modes_7
        self.mode_box["values"] = values
        if self.mode.get() not in values:
            self.mode.set(values[0])

    @staticmethod
    def _non_collinear_triangle(points):
        a, b, c = points
        return (b[0] - a[0]) * (c[1] - a[1]) != (b[1] - a[1]) * (c[0] - a[0])

    def _triangle(self, transform):
        for _ in range(500):
            vertices = random.sample([(x, y) for x in range(-4, 5) for y in range(-4, 5) if (x, y) != (0, 0)], 3)
            if not self._non_collinear_triangle(vertices):
                continue
            targets = [transform(p) for p in vertices]
            if all(self.ctx.cartesian.valid(q) and q != p for p, q in zip(vertices, targets)):
                return vertices, targets
        raise RuntimeError("não foi possível gerar polígono válido")

    def new_round(self):
        self._configure_modes()
        self.progress = []
        self.vertex_index = 0
        self.source_vertices = []
        self.target_vertices = []
        mode = self.mode.get()
        lo, hi = self.ctx.cartesian.lo, self.ctx.cartesian.hi

        if mode == "Pares ordenados":
            points = [(x, y) for x in range(lo, hi + 1) for y in range(lo, hi + 1) if (x, y) != self.ctx.rounds.last_target]
            target = random.choice(points)
            prompt = f"Localize o ponto {target}."
            meta = {**cartesian_bncc_meta(self.ctx.cartesian.year), "mode": mode}
        elif mode == "Polígonos × inteiro":
            k = random.choice((-2, 2))
            self.source_vertices, self.target_vertices = self._triangle(lambda p: (p[0] * k, p[1] * k))
            target = tuple(self.target_vertices)
            prompt = f"Multiplique por {k} as coordenadas dos vértices A, B e C. Marque A′, B′ e C′ nesta ordem."
            meta = {"bncc": "EF07MA19", "mode": mode, "k": k, "vertices": self.source_vertices, "target_vertices": self.target_vertices}
        elif mode == "Simetria":
            axis = random.choice(("eixo x", "eixo y", "origem"))

            def mirror(p):
                x, y = p
                if axis == "eixo x":
                    return (x, -y)
                if axis == "eixo y":
                    return (-x, y)
                return (-x, -y)

            self.source_vertices, self.target_vertices = self._triangle(mirror)
            target = tuple(self.target_vertices)
            prompt = f"Construa o polígono simétrico em relação ao {axis}. Marque A′, B′ e C′."
            meta = {"bncc": "EF07MA20", "mode": mode, "axis": axis, "vertices": self.source_vertices, "target_vertices": self.target_vertices}
        elif mode == "Translação":
            dx, dy = random.choice(((2, 1), (-2, 1), (1, -2), (-1, -2)))
            self.source_vertices, self.target_vertices = self._triangle(lambda p: (p[0] + dx, p[1] + dy))
            target = tuple(self.target_vertices)
            prompt = f"Translade o polígono pelo vetor ({dx:+d}, {dy:+d}). Marque A′, B′ e C′."
            meta = {"bncc": "EF07MA21", "mode": mode, "vector": (dx, dy), "vertices": self.source_vertices, "target_vertices": self.target_vertices}
        else:
            self.source_vertices, self.target_vertices = self._triangle(lambda p: (-p[1], p[0]))
            target = tuple(self.target_vertices)
            prompt = "Rotacione o polígono 90° no sentido anti-horário em torno da origem. Marque A′, B′ e C′."
            meta = {"bncc": "EF07MA21", "mode": mode, "angle": 90, "vertices": self.source_vertices, "target_vertices": self.target_vertices}

        self.ctx.rounds.start(Challenge(prompt, target, meta))
        self.cursor = (0, 0)
        self._last_gesture_cursor = None
        self.message.set("Aponte/mova até a resposta e confirme.")
        self.draw()
        self.ctx.ui.update_status()

    def handle_selection(self, value, source):
        challenge = self.ctx.rounds.state.challenge
        if self.target_vertices:
            expected = tuple(self.target_vertices[self.vertex_index])
            correct = value == expected
            final = correct and self.vertex_index == len(self.target_vertices) - 1
            attempt = self.ctx.submit(self.id, value, correct, source, target=expected, finish=final, vertex=self.vertex_index + 1)
            if attempt is None:
                return
            if correct:
                self.progress.append(value)
                self.vertex_index += 1
                if final:
                    self.message.set("Transformação concluída: polígono imagem construído.")
                else:
                    name = chr(ord("A") + self.vertex_index)
                    self.message.set(f"Vértice correto. Agora marque {name}′.")
            else:
                self.message.set(f"{value} não é o próximo vértice. {self.feedback_for_point(value, expected)}")
        else:
            target = challenge.target
            correct = value == target
            self.ctx.submit(self.id, value, correct, source, finish=correct)
            self.message.set("Ponto correto." if correct else self.feedback_for_point(value, target))
        self.draw()

    def _draw_polygon(self, vertices, outline, width=3, labels=False, prime=False):
        if not vertices:
            return
        pixels = [self.ctx.cartesian.coord_to_px(*p, self.rect) for p in vertices]
        if len(pixels) >= 2:
            closed = pixels + ([pixels[0]] if len(pixels) >= 3 else [])
            self.canvas.create_line(*[z for p in closed for z in p], fill=outline, width=self.scale(width))
        for i, (x, y) in enumerate(pixels):
            r = self.scale(5)
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=outline, outline="")
            if labels:
                label = chr(ord("A") + i) + ("′" if prime else "")
                self.canvas.create_text(
                    x + self.scale(13),
                    y - self.scale(12),
                    text=label,
                    font=self.font("tiny_bold"),
                    fill=outline,
                )

    def draw(self):
        if not hasattr(self, "canvas"):
            return
        self.draw_grid()
        self.draw_prompt()
        colors = self.colors()
        self._draw_polygon(self.source_vertices, colors["muted"], labels=True)
        self._draw_polygon(self.progress, colors["accent"], width=4, labels=True, prime=True)
        self.draw_cursor()
