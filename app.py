from __future__ import annotations

import io
import os
import secrets
import time
from typing import Literal

import pyautogui
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(title="ROBO BOT", version="0.1.0")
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


@app.get("/health")
def health():
    return {"status": "ok", "service": "ROBO BOT", "version": "0.1.0"}


@app.get("/screen", dependencies=[Depends(require_key)])
def screen():
    try:
        image = pyautogui.screenshot()
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return Response(content=buffer.getvalue(), media_type="image/png")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Desktop capture unavailable: {type(exc).__name__}") from exc


@app.post("/action", dependencies=[Depends(require_key)])
def action(command: Action):
    try:
        if command.type in {"key_down", "key_up", "press"}:
            key = (command.key or "").lower()
            if key not in ALLOWED_KEYS:
                raise HTTPException(status_code=400, detail="Key is not in the allowed input list")
            if command.type == "key_down":
                pyautogui.keyDown(key)
            elif command.type == "key_up":
                pyautogui.keyUp(key)
            else:
                pyautogui.press(key)
        elif command.type == "mouse_move":
            if command.x is None or command.y is None:
                raise HTTPException(status_code=400, detail="x and y are required")
            width, height = pyautogui.size()
            if command.x >= width or command.y >= height:
                raise HTTPException(status_code=400, detail="Coordinates exceed screen bounds")
            pyautogui.moveTo(command.x, command.y, duration=0.15)
        elif command.type == "mouse_click":
            pyautogui.click(button=command.button)
        elif command.type == "wait":
            time.sleep(command.seconds)
        return {"ok": True, "action": command.type}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Desktop input unavailable: {type(exc).__name__}") from exc
