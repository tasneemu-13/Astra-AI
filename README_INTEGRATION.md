# AI Judiciary — Integrated Platform

This package provides one homepage for two preserved applications:

- **JusticeLink AI** — judicial analytics and procedural case-prioritization workspace.
- **CrimeVision AI** — multimodal forensic evidence analysis workspace.

## Integration design

The applications run as three local Streamlit services:

| Service | URL | Purpose |
|---|---|---|
| Unified portal | http://127.0.0.1:8501 | Shared homepage and module launcher |
| JusticeLink AI | http://127.0.0.1:8502 | Existing JusticeLink Streamlit application |
| CrimeVision AI | http://127.0.0.1:8503 | Existing CrimeVision Streamlit application |

Each module runs in its own process and port. This deliberately isolates Streamlit
session state, page configuration, CSS, uploads and runtime dependencies. The original
module source files have not been rewritten to force them into a common runtime.

## Requirements

- Python 3.10 or newer
- Internet access for first-time Python package installation
- Windows, macOS or Linux

## Run on Windows

Open PowerShell in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run_all.py
```

Alternatively, after dependencies are installed, double-click `START_HERE_WINDOWS.bat`.

## Run on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
chmod +x START_HERE_MAC_LINUX.sh
./START_HERE_MAC_LINUX.sh
```

Keep the launcher terminal open. Press `Ctrl+C` there to stop all three services.

## Optional API

JusticeLink's existing FastAPI service is retained at
`JusticeLink-AI/src/justicelink/api.py`. It is not required by the existing Streamlit
workspace or the integrated launcher. To run it separately:

```powershell
cd JusticeLink-AI
$env:PYTHONPATH="src"
uvicorn justicelink.api:app --reload --port 8000
```

API documentation: http://127.0.0.1:8000/docs

## Important boundaries

- The homepage launches each original module; it does not merge their databases or
  transfer case/evidence data between them.
- CrimeVision's no-key demo mode includes simulated detections/tracking/transcript
  fallback behaviour. Do not represent demo output as verified forensic analysis.
- AI-assisted outputs require qualified human verification. Neither module makes
  autonomous judicial decisions.
- For production deployment, configure HTTPS, authentication, role-based access,
  secure evidence storage, retention controls, audit logging and secrets management.
- The React/Vite frontend source included in the JusticeLink project is preserved.
  The integrated launcher uses its existing Streamlit application entry point because
  that is the supplied working multi-page module entry point.

## Project contents

- `portal.py` — unified homepage
- `run_all.py` — starts and stops all three Streamlit processes
- `JusticeLink-AI/` — original JusticeLink project files (excluding Git history,
  installed `node_modules`, generated frontend build and transient caches)
- `CrimeVision-AI/` — original CrimeVision project files
- `requirements.txt` — combined Python runtime dependencies
