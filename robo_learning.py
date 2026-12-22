from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from PIL import Image

DATA_DIR = Path(os.getenv("ROBO_BOT_DATA", "data"))
DEMO_FILE = DATA_DIR / "demonstrations.jsonl"
STATE_FILE = DATA_DIR / "agent_state.json"


def _hash_image(image: Image.Image) -> int:
    pixels = list(image.convert("L").resize((8, 8)).getdata())
    mean = sum(pixels) / len(pixels)
    value = 0
    for pixel in pixels:
        value = (value << 1) | int(pixel >= mean)
    return value


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def load_state() -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"recording": False, "samples": 0}


def save_state(state: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state), encoding="utf-8")


def record(image: Image.Image, action: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DEMO_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"hash": _hash_image(image), "action": action}) + "\n")
    state = load_state()
    state["samples"] = int(state.get("samples", 0)) + 1
    save_state(state)


def choose_action(image: Image.Image, max_distance: int = 7) -> dict[str, Any] | None:
    if not DEMO_FILE.exists():
        return None
    current = _hash_image(image)
    best: tuple[int, dict[str, Any]] | None = None
    with DEMO_FILE.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                sample = json.loads(line)
                distance = hamming(current, int(sample["hash"]))
                action = sample["action"]
            except (ValueError, KeyError, TypeError, json.JSONDecodeError):
                continue
            if best is None or distance < best[0]:
                best = (distance, action)
    if best is None or best[0] > max_distance:
        return None
    return {"distance": best[0], "action": best[1]}
