from __future__ import annotations

import io
import os
import secrets
import time
from typing import Literal

import pyautogui
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from PIL import Image
from pydantic import BaseModel, Field

from robo_learning import choose_action, load_state, record, save_state

app = FastAPI(title="ROBO BOT", version="0.2.0")
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.08

API_KEY = os.getenv("ROBO_BOT_API_KEY", "")
ALLOWED_KEYS = {
    "w", "a", "s", "d", "space", "shift", "ctrl", "alt",
    "up", "down", "left", "right", "e", "f", "q", "r",
    "1", "2", "3", "4", "5",
}


def require_key(x_api_key: str | None = Header(default=None)) -> None:
    if not API_KEY:
        raise HTTPException(status_code=503, detail="ROBO_BOT_API_KEY is not configured")
    if not x_api_key or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="Invalid API key")


class Action(BaseModel):
    type: Literal["key_down", "key_up", "press", "mouse_move", "mouse_click", "wait"]
    key: str | None = None
    x: int | None = Field(default=None, ge=0, le=10000)
    y: int | None = Field(default=None, ge=0, le=10000)
    button: Literal["left", "right", "middle"] = "left"
    seconds: float = Field(default=0.2, ge=0, le=3)


def desktop_image() -> Image.Image:
    try:
        return pyautogui.screenshot()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Desktop capture unavailable: {type(exc).__name__}") from exc


def execute(command: dict) -> None:
    kind = command.get("type")
    if kind in {"key_down", "key_up", "press"}:
        key = str(command.get("key") or "").lower()
        if key not in ALLOWED_KEYS:
            raise HTTPException(status_code=400, detail="Key is not in the allowed input list")
        if kind == "key_down":
            pyautogui.keyDown(key)
        elif kind == "key_up":
            pyautogui.keyUp(key)
        else:
            pyautogui.press(key)
    elif kind == "mouse_move":
        x, y = command.get("x"), command.get("y")
        if not isinstance(x, int) or not isinstance(y, int):
            raise HTTPException(status_code=400, detail="x and y are required")
        width, height = pyautogui.size()
        if x >= width or y >= height:
            raise HTTPException(status_code=400, detail="Coordinates exceed screen bounds")
        pyautogui.moveTo(x, y, duration=0.15)
    elif kind == "mouse_click":
        button = command.get("button", "left")
        if button not in {"left", "right", "middle"}:
            raise HTTPException(status_code=400, detail="Invalid mouse button")
        pyautogui.click(button=button)
    elif kind == "wait":
        time.sleep(min(max(float(command.get("seconds", 0.2)), 0), 3))


@app.get("/health")
def health():
    return {"status": "ok", "service": "ROBO BOT", "version": "0.2.0"}


@app.get("/screen", dependencies=[Depends(require_key)])
def screen():
    image = desktop_image()
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return Response(content=buffer.getvalue(), media_type="image/png")


@app.post("/action", dependencies=[Depends(require_key)])
def action(command: Action):
    image_before = desktop_image() if load_state().get("recording") else None
    payload = command.model_dump()
    execute(payload)
    if image_before is not None and command.type in {"key_down", "key_up", "press"}:
        record(image_before, payload)
    return {"ok": True, "action": command.type, "recorded": image_before is not None}


@app.post("/demo/start", dependencies=[Depends(require_key)])
def demo_start():
    state = load_state()
    state["recording"] = True
    save_state(state)
    return {"ok": True, "recording": True, "message": "Play normally using /action to record examples."}


@app.post("/demo/stop", dependencies=[Depends(require_key)])
def demo_stop():
    state = load_state()
    state["recording"] = False
    save_state(state)
    return {"ok": True, "recording": False, "samples": state.get("samples", 0)}


@app.get("/agent/status", dependencies=[Depends(require_key)])
def agent_status():
    state = load_state()
    return {"recording": state.get("recording", False), "samples": state.get("samples", 0), "mode": "visual-demonstration-matching", "autonomous_loop": False}


@app.post("/agent/step", dependencies=[Depends(require_key)])
def agent_step():
    if load_state().get("recording"):
        raise HTTPException(status_code=409, detail="Stop demonstration recording before running the agent")
    result = choose_action(desktop_image())
    if result is None:
        return {"ok": False, "decision": "no_confident_match", "executed": False, "message": "No similar demonstration found; stopped safely."}
    execute(result["action"])
    return {"ok": True, "decision": "matched_demonstration", "visual_distance": result["distance"], "executed": True, "action": result["action"]}
