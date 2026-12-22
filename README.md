# ROBO BOT

A desktop game-agent prototype that learns simple keyboard behavior from demonstrations and replays matching actions when the current screen looks similar.

## Features
- Authenticated FastAPI desktop controller
- Live screenshot endpoint
- Allowlisted keyboard and mouse controls
- Demonstration recording through the controller
- Visual nearest-example matching
- Bounded background play loop with a user stop endpoint
- Stops when it cannot find a confident visual match

## Setup
Requires Python 3.11+ and a real graphical desktop session (Windows, macOS, or Linux/X11).

```bash
pip install -r requirements.txt
export ROBO_BOT_API_KEY="use-a-long-random-secret"
uvicorn app:app --host 127.0.0.1 --port 8765
```

PowerShell:
```powershell
$env:ROBO_BOT_API_KEY="use-a-long-random-secret"
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765/docs` locally and set the `X-API-Key` header.

## Learning workflow
1. Call `POST /demo/start`.
2. Play using keyboard actions sent through `POST /action`. Only these keyboard requests are recorded with the screen observed just before the action; ordinary physical keyboard input and mouse actions are not recorded.
3. Call `POST /demo/stop`.
4. Call `POST /agent/step` for one action, or `POST /agent/run` for a bounded loop.
5. Call `POST /agent/stop` to request an immediate stop.
6. Check `GET /agent/status` for sample count and runtime state.

Example run request:
```json
{"max_steps": 20, "interval_seconds": 0.5}
```
The loop is capped at 100 steps per request and stops on a missing visual match, an error, the step limit, or a stop request.

## Endpoints
- `GET /health`
- `GET /screen`
- `POST /action`
- `POST /demo/start`
- `POST /demo/stop`
- `GET /agent/status`
- `POST /agent/step`
- `POST /agent/run`
- `POST /agent/stop`

## Honest limitations
This is still an early imitation-learning prototype, not a human-level player. It uses 8x8 grayscale image hashes and reuses a demonstrated keyboard action. It does not understand game objects, infer goals, learn general strategies, or reason like a person. The loop automates repeated visual matching; it is not advanced real-time AI vision. It has not been tested against Roblox games.

GitHub stores source code; it does not provide a persistent graphical PC. A separate desktop/cloud VM with a display is required. Use only ordinary visible controls and follow each game's rules. Do not share account passwords or session cookies with this service.
