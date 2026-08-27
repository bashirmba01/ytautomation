# Shorts OS — YouTube Shorts Automation

AI content production system: Next.js dashboard + FastAPI backend + SQLite
(PostgreSQL-ready), with a provider failover engine that rotates bulk
free/paid API keys automatically when quotas run out.

## Architecture

```
Next.js dashboard (localhost:3000)
        |
FastAPI backend (localhost:8000)  -- API docs: /docs
        |
        +-- SQLite (shorts.db)        channels, projects, provider_keys
        |
        +-- FailoverExecutor          priority chain per capability:
              tts:   edge-tts (free, unlimited) -> elevenlabs -> openai-tts
              llm:   ollama (local, unlimited)  -> gemini -> groq -> openrouter
              image: pollinations (free)        -> pexels -> gemini-image
```

When a key returns a quota error (HTTP 429), it is put on cooldown until
midnight and the next key is tried automatically. Transient errors cool down
for 5 minutes. Invalid keys are disabled. Watch it live on the dashboard's
Provider Pool panel or `GET /providers/keys`.

## Setup (Windows, VS Code)

```powershell
git clone https://github.com/bashirmba01/ytautomation.git
cd ytautomation
code .
```

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env    # then fill in any API keys (optional)
fastapi dev app/main.py
```

Backend runs at http://localhost:8000 — API docs at http://localhost:8000/docs

**If `python -m venv .venv` hangs or fails** (broken pip component):

```powershell
python -m pip install --upgrade pip
python -m pip install virtualenv
python -m virtualenv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Dashboard at http://localhost:3000

### Tests

```powershell
cd backend
.venv\Scripts\python -m pytest tests/ -v
```

## API keys (all optional — local/free providers work with zero keys)

Put comma-separated keys in `backend/.env` — multiple keys per provider are
rotated automatically:

```
GEMINI_API_KEYS=key1,key2,key3
GROQ_API_KEYS=key1,key2
PEXELS_API_KEYS=key1
ELEVENLABS_API_KEYS=key1
OPENAI_API_KEYS=key1
MAX_CHANNELS=4
```

Free key sources: Google AI Studio (one key per GCP project = separate free
quota), Groq, OpenRouter (`:free` models), Pexels. Voice and scripts work with
**no keys at all** via Edge-TTS and (once installed) Ollama.

## Roadmap

- [x] Phase 1: foundation — channels, projects, statuses, dashboard
- [x] Phase 1.5: provider failover engine + bulk key rotation
- [ ] Phase 2: Content Brain — topic generator, duplicate checker, scorer,
      research, hook generator, script generator, scene planner
- [ ] Phase 3: voice generation + word-timestamp captions
- [ ] Phase 4: FFmpeg render worker (Redis queue) + review UI
- [ ] Phase 5: YouTube Data API upload + analytics feedback loop
