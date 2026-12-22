# ROBO BOT

A personal computer-use agent prototype. The first milestone is a visible, authenticated desktop controller that can capture its own screen and perform a small allowlist of keyboard and mouse actions.

## Current scope
- FastAPI control service
- API-key authentication
- Screenshot endpoint
- Allowlisted keyboard and mouse actions
- No exploit, anti-cheat bypass, or game-memory modification

## Requirements
- Python 3.11+
- A desktop session with a display (Windows, macOS, or Linux/X11)
- Install dependencies: `pip install -r requirements.txt`

## Run
Set an API key before starting:

```bash
export ROBO_BOT_API_KEY="replace-with-a-long-random-secret"
uvicorn app:app --host 127.0.0.1 --port 8765
```

On Windows PowerShell:

```powershell
$env:ROBO_BOT_API_KEY="replace-with-a-long-random-secret"
python -m uvicorn app:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765/docs` on the same computer. Send the key in the `X-API-Key` header.

## API
- `GET /health` — service status
- `GET /screen` — current desktop screenshot (PNG)
- `POST /action` — allowlisted key/mouse action

The service intentionally does not expose shell execution or arbitrary scripts. Keep it bound to localhost until a separately secured remote tunnel or private network is configured.

## Important
GitHub stores the source code; it does not provide a persistent graphical computer. A separate desktop/cloud-VM host is required for continuous game sessions. Roblox gameplay automation must use ordinary visible controls and comply with the game's rules.
