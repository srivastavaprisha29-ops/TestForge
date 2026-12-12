# Local application

From a trusted checkout, install pytest==8.3.5 coverage==7.6.12 fastapi==0.115.11 uvicorn==0.34.0 httpx==0.28.1.

Run python -m testforge.export, then python -m uvicorn testforge.api:app --host 127.0.0.1 --port 8000. Open http://127.0.0.1:8000.

The dashboard displays bundled fixture inventory and persisted evidence. No API accepts executable code, repository URLs or filesystem paths. This is a local-only unauthenticated prototype, not a hosted service. Do not expose it publicly. The UI uses plain HTML/JS as an interim dependency-light foundation, not the planned React frontend. Browser verification, remote ingestion, authentication and hardened sandboxing remain pending.
