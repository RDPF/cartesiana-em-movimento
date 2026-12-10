import math
import threading
import time

from .confirm import ConfirmStateMachine


class OneEuro1D:
    def __init__(self, min_cutoff=1.6, beta=0.055, d_cutoff=1.0):
        self.mc = min_cutoff
        self.beta = beta
        self.dc = d_cutoff
        self.reset()

    def reset(self):
        self.x = None
        self.dx = 0.0
        self.t = None

    @staticmethod
    def _alpha(cutoff, dt):
        tau = 1.0 / (2.0 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def __call__(self, x, t):
        if self.x is None:
            self.x = x
            self.t = t
            return x
        dt = max(1e-4, t - self.t)
        dx = (x - self.x) / dt
        ad = self._alpha(self.dc, dt)
        dh = ad * dx + (1.0 - ad) * self.dx
        cutoff = self.mc + self.beta * abs(dh)
        a = self._alpha(cutoff, dt)
        self.x = a * x + (1.0 - a) * self.x
        self.dx = dh
        self.t = t
        return self.x


class GestureEngine:
    """Único proprietário da câmera e do MediaPipe.

    O estado compartilhado entre Tk e a thread da câmera é protegido por lock.
    Plugins só leem ``pointer``/``consume_confirm`` e nunca acessam a câmera.
    """

    def __init__(self, camera_index=0, min_confirm_frames=4):
        self.mode = "Mouse"
        self.pointer_hand = "Direita"
        self.camera_index = camera_index
        self._lock = threading.RLock()
        self._stop = None
        self._thread = None
        self._fx = OneEuro1D()
        self._fy = OneEuro1D()
        self._confirm_sm = ConfirmStateMachine(min_confirm_frames)
        self._pointer = None
        self._confirm = False
        self._frame = None
        self._frame_version = 0
        self._fps = 0.0
        self._status = "Câmera desligada"
        self._restart_pending = False

    @property
    def pointer(self):
        with self._lock:
            return self._pointer

    @pointer.setter
    def pointer(self, value):
        # Mantido para compatibilidade dos testes/diagnósticos da série 2.0.x.
        with self._lock:
            self._pointer = value

    @property
    def confirm(self):
        with self._lock:
            return self._confirm

    @confirm.setter
    def confirm(self, value):
        with self._lock:
            self._confirm = bool(value)

    @property
    def _confirm_latched(self):
        return self._confirm_sm.latched

    @_confirm_latched.setter
    def _confirm_latched(self, value):
        # Compatibilidade temporária: True bloqueia; False rearma.
        with self._lock:
            self._confirm_sm._latched = bool(value)
            self._confirm_sm._blocked_until_open = bool(value)

    @property
    def status(self):
        with self._lock:
            return self._status

    @status.setter
    def status(self, value):
        with self._lock:
            self._status = str(value)

    @property
    def frame(self):
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    @property
    def fps(self):
        with self._lock:
            return self._fps

    def snapshot(self, since_version=None):
        """Return a thread-safe snapshot.

        If ``since_version`` equals the current frame version, no frame copy is
        made; callers can still read pointer/FPS/status.
        """
        with self._lock:
            version = self._frame_version
            unchanged = since_version is not None and version == since_version
            frame = None if unchanged or self._frame is None else self._frame.copy()
            return frame, version, self._pointer, self._fps, self._status

    def set_mode(self, mode):
        if mode != "Gestos":
            self.stop_camera()
        with self._lock:
            self.mode = mode
        self.reset_transient()

    def reset_transient(self):
        with self._lock:
            self._pointer = None
            self._confirm = False
            self._fx.reset()
            self._fy.reset()
            # Invariante 6: após reset, é obrigatório observar mão aberta.
            self._confirm_sm.reset()

    def consume_confirm(self):
        with self._lock:
            value = self._confirm
            self._confirm = False
            return value

    def feed_observation(self, pointer, confirm_closed, timestamp=None):
        """Entrada pura/testável usada pela thread e pela suíte de regressão."""
        now = time.perf_counter() if timestamp is None else float(timestamp)
        with self._lock:
            if pointer is None:
                self._pointer = None
                # A confirmação pertence ao quadro/ponteiro que a originou.
                # Se o ponteiro desaparece antes do Tk consumi-la, descarte-a.
                self._confirm = False
            else:
                x, y = pointer
                x = self._fx(float(x), now)
                y = self._fy(float(y), now)
                self._pointer = (max(0.0, min(1.0, x)), max(0.0, min(1.0, y)))
            if self._confirm_sm.update(confirm_closed, self._pointer is not None):
                self._confirm = True

    def start_camera(self):
        with self._lock:
            if self._thread and self._thread.is_alive():
                # Se a thread antiga já está encerrando, memorize a intenção de
                # reabrir. O reinício será feito somente depois do release().
                if self._stop is not None and self._stop.is_set():
                    self._restart_pending = True
                    self._status = "Aguardando a câmera encerrar para reiniciar..."
                    return True
                return False
            self._restart_pending = False
            self._stop = threading.Event()
            self._status = "Abrindo câmera..."
            thread = threading.Thread(target=self._run, daemon=True, name="cartesiana-camera")
            self._thread = thread
            thread.start()
            return True

    def stop_camera(self, timeout=2.0, cancel_pending=True):
        with self._lock:
            stop = self._stop
            thread = self._thread
            if cancel_pending:
                self._restart_pending = False
        if stop:
            stop.set()
        if thread and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=timeout)
        with self._lock:
            alive = bool(thread and thread.is_alive())
            self._status = "Encerrando câmera..." if alive else "Câmera desligada"
            # Só limpe a referência se ainda for a mesma thread observada.
            if not alive and self._thread is thread:
                self._thread = None
                self._stop = None
            self._frame = None
        self.reset_transient()
        return not alive

    def set_pointer_hand(self, hand):
        if hand not in ("Direita", "Esquerda"):
            raise ValueError("mão deve ser 'Direita' ou 'Esquerda'")
        with self._lock:
            self.pointer_hand = hand
        self.reset_transient()

    @staticmethod
    def _fist(lm):
        return sum(lm[tip][1] > lm[pip][1] for tip, pip in ((8, 6), (12, 10), (16, 14), (20, 18))) >= 3

    @staticmethod
    def _pointing(lm):
        return (
            lm[8][1] < lm[6][1]
            and sum(lm[tip][1] < lm[pip][1] for tip, pip in ((12, 10), (16, 14), (20, 18))) <= 1
        )

    def _run(self):
        cap = None
        hands = None
        try:
            import cv2
            import mediapipe as mp

            cap = cv2.VideoCapture(self.camera_index)
            if not cap.isOpened():
                raise RuntimeError("Não foi possível abrir a webcam.")
            try:
                cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
            except Exception:
                pass
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            hands = mp.solutions.hands.Hands(
                max_num_hands=2,
                model_complexity=1,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            last = time.perf_counter()
            count = 0
            fail_count = 0
            while self._stop and not self._stop.is_set():
                ok, bgr = cap.read()
                if not ok:
                    fail_count += 1
                    if fail_count >= 10:
                        self.status = "Câmera sem quadros; tentando novamente..."
                    time.sleep(0.03)
                    continue
                fail_count = 0
                bgr = cv2.flip(bgr, 1)
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                res = hands.process(rgb)
                now = time.perf_counter()
                count += 1
                if now - last >= 0.5:
                    with self._lock:
                        self._fps = count / (now - last)
                    count = 0
                    last = now

                pointer_lm = None
                confirm_pose = False
                handed = res.multi_handedness or []
                landmarks = res.multi_hand_landmarks or []
                wanted = "Right" if self.pointer_hand == "Direita" else "Left"
                for i, hand in enumerate(landmarks):
                    lm = [(p.x, p.y, p.z) for p in hand.landmark]
                    label = handed[i].classification[0].label if i < len(handed) else ""
                    if label == wanted and self._pointing(lm):
                        pointer_lm = lm
                    elif label != wanted and self._fist(lm):
                        confirm_pose = True
                    mp.solutions.drawing_utils.draw_landmarks(bgr, hand, mp.solutions.hands.HAND_CONNECTIONS)

                pointer = None
                if pointer_lm:
                    # ROI expandida: bordas pedagógicas são alcançáveis sem tirar a mão da imagem.
                    x, y = pointer_lm[8][0], pointer_lm[8][1]
                    pointer = (max(0.0, min(1.0, (x - 0.12) / 0.76)), max(0.0, min(1.0, (y - 0.08) / 0.84)))
                self.feed_observation(pointer, confirm_pose, now)

                frame = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                with self._lock:
                    self._frame = frame
                    self._frame_version += 1
                    self._status = f"{len(landmarks)} mão(ãos) • {self._fps:.0f} fps"
        except Exception as exc:
            self.status = "Erro de câmera: " + str(exc)
        finally:
            try:
                if hands is not None:
                    hands.close()
            finally:
                if cap is not None:
                    cap.release()
            current = threading.current_thread()
            restart = False
            with self._lock:
                # Uma thread antiga nunca pode apagar a referência de uma nova.
                if self._thread is current:
                    self._thread = None
                    self._stop = None
                    restart = self._restart_pending and self.mode == "Gestos"
                    self._restart_pending = False
                if not self._status.startswith("Erro de câmera"):
                    self._status = "Reabrindo câmera..." if restart else "Câmera desligada"
            if restart:
                self.start_camera()
