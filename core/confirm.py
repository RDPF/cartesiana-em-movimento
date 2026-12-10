class ConfirmStateMachine:
    """Converte pose de punho em evento de confirmação sem fantasmas.

    Regras:
    - confirmação exige ``min_closed_frames`` quadros consecutivos;
    - só pode nascer enquanto o ponteiro está presente;
    - se o punho fechar sem ponteiro, a sequência fica bloqueada até reabrir;
    - ``reset()`` também bloqueia até uma pose aberta, evitando confirmação ao
      trocar rodada/modo/mão enquanto o estudante mantém o punho fechado.
    """

    def __init__(self, min_closed_frames=4):
        self.min_closed_frames = max(1, int(min_closed_frames))
        self._closed_frames = 0
        self._latched = False
        self._blocked_until_open = True

    @property
    def latched(self):
        return self._latched

    @property
    def blocked_until_open(self):
        return self._blocked_until_open

    def reset(self):
        self._closed_frames = 0
        self._latched = True
        self._blocked_until_open = True

    def update(self, closed, pointer_present):
        closed = bool(closed)
        pointer_present = bool(pointer_present)

        if not closed:
            self._closed_frames = 0
            self._latched = False
            self._blocked_until_open = False
            return False

        if self._blocked_until_open:
            self._latched = True
            return False

        if not pointer_present:
            # Uma contração iniciada sem ponteiro nunca deve ficar "pendente".
            self._closed_frames = 0
            self._latched = True
            self._blocked_until_open = True
            return False

        if self._latched:
            return False

        self._closed_frames += 1
        if self._closed_frames >= self.min_closed_frames:
            self._latched = True
            return True
        return False
