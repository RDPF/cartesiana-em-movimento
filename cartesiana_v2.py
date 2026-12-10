import importlib.util
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from core.audio import AudioFeedback
from core.cartesian import CartesianEngine
from core.context import AppContext, UIBridge
from core.gesture import GestureEngine
from core.layout import LayoutManager
from core.rounds import RoundManager
from core.scoring import ScoreManager
from core.storage import EventLogger, Persistence
from core.theme import ThemeManager
from plugins import PLUGINS

VERSION = "2.2.4"
VALID_YEARS = ("6º ano", "7º ano")
VALID_INPUTS = ("Gestos", "Mouse", "Teclado")
VALID_HANDS = ("Direita", "Esquerda")
VALID_SCALES = ("100%", "125%", "150%")


class App:
    def __init__(self, root):
        self.root = root
        root.title("Cartesiana em Movimento v" + VERSION)
        root.geometry("1280x720")
        root.minsize(960, 620)

        self.store = Persistence()
        cfg = self.store.load()
        year = cfg.get("year") if cfg.get("year") in VALID_YEARS else "6º ano"
        input_mode = cfg.get("input") if cfg.get("input") in VALID_INPUTS else "Mouse"
        pointer_hand = cfg.get("pointer_hand") if cfg.get("pointer_hand") in VALID_HANDS else "Direita"
        scale = cfg.get("font_scale") if cfg.get("font_scale") in VALID_SCALES else "100%"

        self.year = tk.StringVar(value=year)
        self.input = tk.StringVar(value=input_mode)
        self.audio = tk.BooleanVar(value=bool(cfg.get("audio_feedback", False)))
        self.high_contrast = tk.BooleanVar(value=bool(cfg.get("high_contrast", False)))
        self.font_scale = tk.StringVar(value=scale)

        self.theme = ThemeManager(root)
        self.theme.set_high_contrast(self.high_contrast.get())
        self.theme.set_scale(self._scale_factor())
        self.audio_feedback = AudioFeedback(root)

        self.cartesian = CartesianEngine(year)
        self.gesture = GestureEngine(min_confirm_frames=4)
        self.gesture.pointer_hand = pointer_hand
        self.rounds = RoundManager()
        self.score = ScoreManager()
        self.logger = EventLogger()
        self.layout = LayoutManager(root, self.theme)
        self.plugin = None
        self.status = tk.StringVar()
        self.camera_label = None
        self._preview_version = -1
        self._photo = None
        self._tick_job = None
        self._auto_job = None
        self._focus_job = None
        self._home_canvas = None

        bridge = UIBridge(
            update_status=self.update_status,
            schedule=self.root.after,
            sound=self._sound,
            round_finished=self._round_finished,
            palette=self.palette,
            new_round=self.new_round,
            font=self.theme.font,
            scale=self.theme.scale,
        )
        self.ctx = AppContext(
            self.cartesian,
            self.gesture,
            self.rounds,
            self.score,
            self.store,
            self.logger,
            bridge,
        )
        self.logger.log("app_start", version=VERSION, year=year, input=input_mode)
        self.home()
        self._tick_job = self.root.after(16, self.tick)

    def _scale_factor(self):
        return int(self.font_scale.get().rstrip("%")) / 100.0

    def palette(self):
        return dict(self.theme.palette)

    def contrast_change(self):
        self.theme.set_high_contrast(self.high_contrast.get())
        self.save_cfg()
        if self._home_canvas is not None:
            try:
                self._home_canvas.configure(bg=self.theme.palette["ui_bg"])
            except tk.TclError:
                pass
        if self.plugin and hasattr(self.plugin, "draw"):
            self.plugin.draw()
        if self.plugin and hasattr(self.plugin, "refresh_program"):
            self.plugin.refresh_program()

    def apply_scale(self, save=True):
        self.theme.set_scale(self._scale_factor())
        if save:
            self.save_cfg()
        if self.plugin and hasattr(self.plugin, "draw"):
            self.plugin.draw()
        if self.plugin and hasattr(self.plugin, "refresh_program"):
            self.plugin.refresh_program()

    def _sound(self, correct):
        if self.audio.get():
            self.audio_feedback.play(bool(correct))

    def _cancel_auto_advance(self):
        if self._auto_job:
            try:
                self.root.after_cancel(self._auto_job)
            except tk.TclError:
                pass
            self._auto_job = None

    def _cancel_focus(self):
        if self._focus_job:
            try:
                self.root.after_cancel(self._focus_job)
            except tk.TclError:
                pass
            self._focus_job = None

    def _schedule_focus(self):
        self._cancel_focus()
        plugin = self.plugin
        if not plugin or not hasattr(plugin, "focus_input"):
            return

        def focus_if_current():
            self._focus_job = None
            if self.plugin is not plugin:
                return
            try:
                plugin.focus_input()
            except tk.TclError:
                pass

        try:
            self._focus_job = self.root.after_idle(focus_if_current)
        except tk.TclError:
            self._focus_job = None

    def _round_finished(self, plugin_id, round_index):
        plugin = self.plugin
        auto_advance = bool(plugin and plugin.id == plugin_id and getattr(plugin, "auto_advance", False))
        if self.gesture.mode != "Gestos" and not auto_advance:
            return
        self._cancel_auto_advance()

        def advance():
            self._auto_job = None
            if not self.plugin or self.plugin.id != plugin_id:
                return
            if self.rounds.state.index != round_index or not self.rounds.state.finished:
                return
            self.new_round()

        delay = int(getattr(plugin, "auto_advance_delay_ms", 1400)) if auto_advance else 1400
        self._auto_job = self.root.after(max(250, delay), advance)

    def save_cfg(self):
        self.store.save(
            {
                "year": self.year.get(),
                "input": self.input.get(),
                "pointer_hand": self.gesture.pointer_hand,
                "audio_feedback": bool(self.audio.get()),
                "font_scale": self.font_scale.get(),
                "high_contrast": bool(self.high_contrast.get()),
            }
        )

    def _close_plugin(self):
        self._cancel_auto_advance()
        self._cancel_focus()
        if not self.plugin:
            return
        try:
            self.plugin.close()
        except Exception as exc:
            self.logger.log("plugin_close_error", plugin=getattr(self.plugin, "id", "?"), error=repr(exc))
        self.plugin = None

    def home(self):
        self.gesture.stop_camera()
        self._close_plugin()
        self.camera_label = None
        self._photo = None
        self._preview_version = -1
        self._home_canvas = None
        for widget in self.root.winfo_children():
            widget.destroy()

        # A tela inicial mantém apenas as quatro aplicações consolidadas.
        # Duas colunas por duas linhas preservam legibilidade também em
        # notebooks escolares e nas escalas ampliadas de acessibilidade.
        frame = ttk.Frame(self.root, padding=self.theme.scale(10))
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="CARTESIANA EM MOVIMENTO", font=self.theme.font("title")).pack(pady=(2, 1))
        ttk.Label(
            frame,
            text="Aprender coordenadas, inteiros e transformações explorando o plano.",
            font=self.theme.font("body"),
        ).pack()

        bar = ttk.Frame(frame)
        bar.pack(pady=(6, 7))
        ttk.Label(bar, text="Ano:").pack(side="left")
        year_box = ttk.Combobox(bar, textvariable=self.year, values=VALID_YEARS, state="readonly", width=10)
        year_box.pack(side="left", padx=6)
        year_box.bind("<<ComboboxSelected>>", lambda _e: self.year_change())
        ttk.Label(bar, text="Fonte:").pack(side="left", padx=(12, 3))
        scale_box = ttk.Combobox(bar, textvariable=self.font_scale, values=VALID_SCALES, state="readonly", width=7)
        scale_box.pack(side="left")
        scale_box.bind("<<ComboboxSelected>>", lambda _e: self.apply_scale())
        ttk.Checkbutton(bar, text="Som de resposta", variable=self.audio, command=self.save_cfg).pack(side="left", padx=(12, 0))
        ttk.Checkbutton(bar, text="Alto contraste", variable=self.high_contrast, command=self.contrast_change).pack(side="left", padx=(12, 0))

        # Área rolável apenas para os cartões. Em 100% os quatro cartões
        # cabem em duas linhas; em 125/150% a rolagem evita clipping.
        cards_host = ttk.Frame(frame)
        cards_host.pack(fill="both", expand=True)
        self._home_canvas = tk.Canvas(
            cards_host,
            bg=self.theme.palette["ui_bg"],
            highlightthickness=0,
            borderwidth=0,
        )
        cards_scroll = ttk.Scrollbar(cards_host, orient="vertical", command=self._home_canvas.yview)
        self._home_canvas.configure(yscrollcommand=cards_scroll.set)
        self._home_canvas.pack(side="left", fill="both", expand=True)
        cards_scroll.pack(side="right", fill="y")

        grid = ttk.Frame(self._home_canvas)
        grid_window = self._home_canvas.create_window((0, 0), window=grid, anchor="nw")

        def sync_home_scroll(_event=None):
            try:
                self._home_canvas.configure(scrollregion=self._home_canvas.bbox("all"))
            except tk.TclError:
                pass

        def fit_home_width(event):
            try:
                self._home_canvas.itemconfigure(grid_window, width=event.width)
            except tk.TclError:
                pass

        grid.bind("<Configure>", sync_home_scroll)
        self._home_canvas.bind("<Configure>", fit_home_width)

        visible = [(pid, cls) for pid, cls in PLUGINS.items() if self.year.get() in getattr(cls, "years", VALID_YEARS)]
        # Quatro aplicações em ambos os anos => grade estável 2 x 2.
        columns = 2 if len(visible) >= 2 else 1
        for col in range(columns):
            grid.columnconfigure(col, weight=1, uniform="home_col")
        rows = (len(visible) + columns - 1) // columns
        for row in range(rows):
            grid.rowconfigure(row, weight=1, uniform="home_row")

        wrap = self.theme.scale(320 if columns == 2 else 360)
        for i, (pid, cls) in enumerate(visible):
            card = ttk.LabelFrame(grid, padding=self.theme.scale(8))
            card.grid(row=i // columns, column=i % columns, padx=self.theme.scale(5), pady=self.theme.scale(5), sticky="nsew")
            ttk.Label(card, text=cls.title_for_year(self.year.get()), font=self.theme.font("card")).pack(pady=(self.theme.scale(3), self.theme.scale(2)))
            ttk.Label(
                card,
                text=cls.description_for_year(self.year.get()),
                wraplength=wrap,
                justify="center",
            ).pack(pady=(0, self.theme.scale(3)))
            ttk.Button(card, text="ABRIR", command=lambda p=pid: self.open_plugin(p)).pack(pady=self.theme.scale(3), ipadx=self.theme.scale(12))

        tools = ttk.Frame(frame)
        tools.pack(fill="x", pady=(2, 0))
        ttk.Button(tools, text="Resumo da sessão", command=self.show_session_summary).pack(side="left")
        ttk.Button(tools, text="Diagnóstico", command=self.show_diagnostics).pack(side="left", padx=6)
        ttk.Label(tools, text=f"v{VERSION}").pack(side="right")

    def year_change(self):
        self.cartesian.set_year(self.year.get())
        self.save_cfg()
        self.home()

    def open_plugin(self, pid):
        self._close_plugin()
        self.gesture.stop_camera()
        self.gesture.reset_transient()
        cls = PLUGINS[pid]
        self.cartesian.set_year(self.year.get())
        self.rounds.reset()
        self.score.reset()
        self.plugin = cls(self.ctx)

        top, game, side, status = self.layout.game_shell(cls.title_for_year(self.year.get()), self.home, self.new_round)
        ttk.Label(top, text="Entrada:").pack(side="left", padx=(15, 3))
        input_box = ttk.Combobox(top, textvariable=self.input, values=VALID_INPUTS, state="readonly", width=10)
        input_box.pack(side="left")
        input_box.bind("<<ComboboxSelected>>", lambda _e: self.input_change())

        ttk.Label(top, text="Mão que aponta:").pack(side="left", padx=(12, 3))
        hand = tk.StringVar(value=self.gesture.pointer_hand)
        hand_box = ttk.Combobox(top, textvariable=hand, values=VALID_HANDS, state="readonly", width=9)
        hand_box.pack(side="left")
        hand_box.bind("<<ComboboxSelected>>", lambda _e: self.hand_change(hand.get()))
        ttk.Checkbutton(top, text="Som", variable=self.audio, command=self.save_cfg).pack(side="left", padx=(10, 0))
        ttk.Checkbutton(top, text="Contraste", variable=self.high_contrast, command=self.contrast_change).pack(side="left", padx=(6, 0))

        self.camera_label = ttk.Label(side, text="Câmera desligada", anchor="center")
        self.camera_label.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Label(status, textvariable=self.status, font=self.theme.font("body_bold")).pack(side="left")

        self.plugin.build(game)
        self.input_change()
        self.new_round()
        self.logger.log("plugin_open", session_id=self.rounds.session_id, plugin=pid, year=self.year.get())

    def hand_change(self, hand):
        self._cancel_auto_advance()
        self.gesture.set_pointer_hand(hand)
        self.save_cfg()
        self._schedule_focus()

    def input_change(self):
        self._cancel_auto_advance()
        self.gesture.set_mode(self.input.get())
        if self.input.get() == "Gestos":
            self.gesture.start_camera()
        self._schedule_focus()
        self.save_cfg()
        self.update_status()

    def new_round(self):
        if not self.plugin:
            return
        self._cancel_auto_advance()
        self.gesture.reset_transient()
        self.plugin.new_round()
        challenge = self.rounds.state.challenge
        self.logger.log(
            "round_start",
            session_id=self.rounds.session_id,
            plugin=self.plugin.id,
            round=self.rounds.state.index,
            target=challenge.target if challenge else None,
            mode=challenge.meta.get("mode") if challenge else None,
            bncc=challenge.meta.get("bncc") if challenge else None,
        )
        self._schedule_focus()

    def update_status(self):
        state = self.rounds.state
        message = (
            f"Rodada {state.index} • Acertos {self.score.correct} • Tentativas {self.score.attempts} "
            f"• Pontos {self.score.points} • Entrada {self.gesture.mode}"
        )
        if state.finished:
            auto_advance = bool(self.plugin and getattr(self.plugin, "auto_advance", False))
            if self.gesture.mode == "Gestos" or auto_advance:
                message += " • CORRETO — próximo desafio em instantes"
            else:
                message += " • CORRETO — use Novo desafio para continuar"
        self.status.set(message)

    def _update_preview(self):
        if not self.camera_label:
            return
        if self.gesture.mode != "Gestos":
            self.camera_label.config(text="Câmera desligada\nMouse: mover + clique\nTeclado: setas + Enter", image="")
            return
        frame, version, _pointer, _fps, status = self.gesture.snapshot(self._preview_version)
        if version == self._preview_version:
            # Sem copiar o frame, mantenha mensagens de erro/estado atualizadas.
            if self._photo is None:
                self.camera_label.config(text=status, image="")
            else:
                self.camera_label.config(text=status)
            return
        if frame is None:
            self.camera_label.config(text=status, image="")
            self._preview_version = version
            return
        from PIL import Image, ImageTk

        image = Image.fromarray(frame)
        width = max(300, self.camera_label.winfo_width() - 12)
        height = max(220, self.camera_label.winfo_height() - 40)
        image.thumbnail((width, height))
        self._photo = ImageTk.PhotoImage(image)
        self.camera_label.config(image=self._photo, text=status, compound="top")
        self._preview_version = version

    def tick(self):
        try:
            plugin_tick = getattr(self.plugin, "tick", None) if self.plugin else None
            if callable(plugin_tick):
                plugin_tick()
            self._update_preview()
        except Exception as exc:
            import traceback

            self.logger.log("tick_error", error=repr(exc), traceback=traceback.format_exc())
            self.status.set("Erro recuperável na atividade; o programa continua ativo.")
        finally:
            try:
                if self.root.winfo_exists():
                    self._tick_job = self.root.after(16, self.tick)
            except tk.TclError:
                pass

    def show_session_summary(self):
        summary = self.logger.summary_by_plugin()
        window = tk.Toplevel(self.root)
        window.title("Resumo da sessão")
        window.geometry("650x390")
        frame = ttk.Frame(window, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Resumo da sessão", font=self.theme.font("section")).pack(anchor="w")
        ttk.Label(frame, text="Os registros contêm eventos pedagógicos; imagens da câmera não são gravadas.").pack(anchor="w", pady=(2, 8))
        tree = ttk.Treeview(frame, columns=("rounds", "attempts", "correct", "accuracy"), show="headings", height=9)
        for name, text, width in (
            ("rounds", "Rodadas", 90),
            ("attempts", "Tentativas", 100),
            ("correct", "Acertos", 90),
            ("accuracy", "Precisão", 90),
        ):
            tree.heading(name, text=text)
            tree.column(name, width=width, anchor="center")
        tree.pack(fill="both", expand=True)
        names = {pid: cls.title_for_year(self.year.get()) for pid, cls in PLUGINS.items()}
        for plugin, item in sorted(summary.items()):
            tree.insert(
                "",
                "end",
                text=names.get(plugin, plugin),
                values=(item["rounds"], item["attempts"], item["correct"], f"{item['accuracy'] * 100:.0f}%"),
                iid=plugin,
            )
        if summary:
            tree.configure(show="tree headings")
            tree.heading("#0", text="Atividade")
            tree.column("#0", width=190)
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Exportar CSV", command=self.export_session_csv).pack(side="left")
        ttk.Button(buttons, text="Fechar", command=window.destroy).pack(side="right")

    def export_session_csv(self):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=".csv",
            initialfile="cartesiana_sessao.csv",
            filetypes=[("CSV", "*.csv")],
        )
        if not path:
            return
        try:
            self.logger.export_csv(path)
            messagebox.showinfo("Exportação", "Sessão exportada com sucesso.", parent=self.root)
        except OSError as exc:
            messagebox.showerror("Exportação", f"Não foi possível salvar o arquivo: {exc}", parent=self.root)

    def show_diagnostics(self):
        checks = []
        for module in ("cv2", "mediapipe", "PIL"):
            checks.append(f"{module}: {'disponível' if importlib.util.find_spec(module) else 'não instalado'}")
        text = (
            f"Cartesiana em Movimento v{VERSION}\n"
            f"Python: {sys.version.split()[0]}\n"
            f"Sistema de entrada atual: {self.input.get()}\n"
            f"Mão indicadora: {self.gesture.pointer_hand}\n"
            f"Plugins registrados: {len(PLUGINS)}\n"
            f"Log da sessão: {self.logger.path}\n\n" + "\n".join(checks)
        )
        messagebox.showinfo("Diagnóstico", text, parent=self.root)

    def close(self):
        self._cancel_auto_advance()
        self._cancel_focus()
        if self._tick_job:
            try:
                self.root.after_cancel(self._tick_job)
            except tk.TclError:
                pass
        self._close_plugin()
        self.gesture.stop_camera()
        self.save_cfg()
        self.logger.log("app_close")
        self.root.destroy()


def main():
    root = tk.Tk()
    app = App(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
