from abc import ABC, abstractmethod


class GamePlugin(ABC):
    id = "plugin"
    title = "Plugin"
    years = ("6º ano", "7º ano")
    # Plugins podem pedir avanço automático após uma rodada concluída sem
    # duplicar lógica de temporização.  O padrão continua manual.
    auto_advance = False
    auto_advance_delay_ms = 1400

    def __init__(self, ctx):
        self.ctx = ctx
        self._bindings = []
        self._closed = False

    @classmethod
    def title_for_year(cls, year):
        """Título apresentado ao aluno para o ano selecionado."""
        return cls.title

    @classmethod
    def description_for_year(cls, year):
        """Descrição apresentada ao aluno para o ano selecionado."""
        return getattr(cls, "description", "")

    @abstractmethod
    def build(self, parent):
        ...

    @abstractmethod
    def new_round(self):
        ...

    def bind(self, widget, sequence, callback, add="+"):
        """Binding owned by the plugin; always removed on close()."""
        funcid = widget.bind(sequence, callback, add)
        self._bindings.append((widget, sequence, funcid, False))
        return funcid

    def bind_all(self, widget, sequence, callback, add="+"):
        # Mantido apenas por compatibilidade. Plugins da plataforma não o usam.
        funcid = widget.bind_all(sequence, callback, add)
        self._bindings.append((widget, sequence, funcid, True))
        return funcid

    def scale(self, value):
        return self.ctx.ui.scale(value)

    def font(self, role="body"):
        return self.ctx.ui.font(role)

    def close(self):
        if self._closed:
            return
        for widget, sequence, funcid, is_all in reversed(self._bindings):
            try:
                if is_all:
                    widget.unbind_all(sequence)
                elif funcid:
                    widget.unbind(sequence, funcid)
                else:
                    widget.unbind(sequence)
            except Exception:
                pass
        self._bindings.clear()
        self._closed = True
