"""Teste de aceitação manual da webcam/MediaPipe em hardware real.

Uso recomendado no Windows, dentro de uma venv limpa Python 3.12:
    python tools/camera_acceptance.py --hand Direita --seconds 15

Durante o teste, aponte com a mão escolhida e confirme com punho da outra mão.
O script não grava imagens; salva apenas contagens/status em JSON.
"""

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.gesture import GestureEngine


def observe(engine, seconds):
    started = time.time()
    last_version = -1
    frames = 0
    pointer_samples = 0
    confirmations = 0
    max_fps = 0.0
    statuses = []
    while time.time() - started < seconds:
        _frame, version, pointer, fps, status = engine.snapshot(last_version)
        if version != last_version:
            frames += 1
            last_version = version
        if pointer is not None:
            pointer_samples += 1
        if engine.consume_confirm():
            confirmations += 1
        max_fps = max(max_fps, float(fps or 0.0))
        if not statuses or statuses[-1] != status:
            statuses.append(status)
        time.sleep(0.03)
    return {
        "seconds": seconds,
        "frame_versions_seen": frames,
        "pointer_samples": pointer_samples,
        "confirmations": confirmations,
        "max_fps": round(max_fps, 2),
        "statuses": statuses[-20:],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hand", choices=("Direita", "Esquerda"), default="Direita")
    parser.add_argument("--seconds", type=float, default=15.0)
    parser.add_argument("--restart-seconds", type=float, default=4.0)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--output", default="camera_acceptance_report.json")
    args = parser.parse_args()

    modules = {name: bool(importlib.util.find_spec(name)) for name in ("cv2", "mediapipe", "PIL")}
    report = {
        "python": sys.version,
        "platform": sys.platform,
        "modules": modules,
        "camera_index": args.camera,
        "pointer_hand": args.hand,
        "images_recorded": False,
    }
    print("Dependências:", modules)
    if not modules["cv2"] or not modules["mediapipe"]:
        report["result"] = "FAIL_DEPENDENCIES"
        Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
        raise SystemExit("cv2/mediapipe não disponíveis. Instale requirements.txt em uma venv limpa.")

    engine = GestureEngine(camera_index=args.camera, min_confirm_frames=4)
    engine.set_pointer_hand(args.hand)
    engine.mode = "Gestos"
    print("Teste 1: aponte para diferentes regiões e feche o punho da outra mão algumas vezes.")
    engine.start_camera()
    report["first_run"] = observe(engine, args.seconds)
    stopped = engine.stop_camera(timeout=3.0)
    report["first_stop_clean"] = stopped

    print("Teste 2: reinício da webcam.")
    engine.start_camera()
    report["restart_run"] = observe(engine, args.restart_seconds)
    stopped2 = engine.stop_camera(timeout=3.0)
    report["second_stop_clean"] = stopped2

    first = report["first_run"]
    restart = report["restart_run"]
    report["criteria"] = {
        "frames_received": first["frame_versions_seen"] > 3,
        "pointer_detected": first["pointer_samples"] > 0,
        "confirmation_detected": first["confirmations"] > 0,
        "restart_received_frames": restart["frame_versions_seen"] > 1,
        "clean_stops": stopped and stopped2,
    }
    report["result"] = "PASS" if all(report["criteria"].values()) else "REVIEW"
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Relatório salvo em {args.output}")


if __name__ == "__main__":
    main()
