# ROBO BOT

A desktop game-agent prototype that learns simple keyboard behavior from demonstrations and replays a matching action when the current screen looks similar.

## Features
- Authenticated FastAPI desktop controller
- Live screenshot endpoint
- Allowlisted keyboard and mouse controls
- Demonstration recording through the controller
- Visual nearest-example matching for a single agent step
- Safe stop when no close visual match is found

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
2. Play normally and send keyboard actions through `POST /action`. Each keyboard action is paired with the screen observed just before it.
3. Call `POST /demo/stop`.
4. Call `POST /agent/step` to try one visual match and action.
5. Check `GET /agent/status` for the number of examples.

## Endpoints
- `GET /health`
- `GET /screen`
- `POST /action`
- `POST /demo/start`
- `POST /demo/stop`
- `GET /agent/status`
- `POST /agent/step`

## Honest limitations
This is an early imitation-learning prototype, not a human-level player. It matches low-resolution visual hashes and reuses a demonstrated key action; it does not understand arbitrary game scenes, learn general strategies, or continuously play by itself. A future version needs a vision-language model, temporal gameplay state, reward feedback, and a continuously running agent loop. It has not been tested against Roblox games.

GitHub stores source code; it does not provide a persistent graphical PC. A separate desktop/cloud VM with a display is required. Use only ordinary visible controls and follow each game's rules. Do not share account passwords or session cookies with this service.
