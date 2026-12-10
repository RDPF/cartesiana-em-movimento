import sys
import threading


class AudioFeedback:
    """Feedback curto e distinto sem dependências externas.

    No Windows usa ``winsound.Beep`` em uma thread para não bloquear Tk.
    Em outros sistemas usa o sino do Tk como fallback.
    """

    def __init__(self, root):
        self.root = root

    def play(self, correct):
        if sys.platform.startswith("win"):
            threading.Thread(target=self._play_windows, args=(bool(correct),), daemon=True).start()
            return
        self._play_tk(bool(correct))

    @staticmethod
    def _play_windows(correct):
        try:
            import winsound

            if correct:
                winsound.Beep(880, 90)
                winsound.Beep(1175, 110)
            else:
                winsound.Beep(440, 90)
                winsound.Beep(330, 130)
        except Exception:
            pass

    def _play_tk(self, correct):
        try:
            self.root.bell()
            if not correct:
                self.root.after(120, self.root.bell)
        except Exception:
            pass
