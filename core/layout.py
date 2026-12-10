from tkinter import ttk


class LayoutManager:
    """Um shell para todos os plugins: barra, área de trabalho, câmera e status."""

    def __init__(self, root, theme=None):
        self.root = root
        self.theme = theme

    def game_shell(self, title, on_back, on_new):
        for widget in self.root.winfo_children():
            widget.destroy()
        unit = self.theme.scale if self.theme else (lambda value: value)
        top = ttk.Frame(self.root, padding=unit(8))
        top.pack(fill="x")
        ttk.Button(top, text="← Início", command=on_back).pack(side="left")
        ttk.Label(
            top,
            text=title,
            font=self.theme.font("section") if self.theme else "TkDefaultFont",
        ).pack(side="left", padx=unit(12))
        ttk.Button(top, text="Novo desafio", command=on_new).pack(side="right")

        body = ttk.Panedwindow(self.root, orient="horizontal")
        body.pack(fill="both", expand=True, padx=unit(8), pady=unit(4))
        game = ttk.Frame(body)
        side = ttk.Frame(body, width=unit(360))
        body.add(game, weight=3)
        body.add(side, weight=2)

        status = ttk.Frame(self.root, padding=(unit(8), unit(4)))
        status.pack(fill="x")
        return top, game, side, status
