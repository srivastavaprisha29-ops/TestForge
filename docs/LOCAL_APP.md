# Local application

From a trusted checkout, install pytest==8.3.5 coverage==7.6.12 fastapi==0.115.11 uvicorn==0.34.0 httpx==0.28.1.

Run:
```sh
python -m testforge.export
python -m testforge.coverage_evidence --evidence-dir evidence
python -m uvicorn testforge.api:app --host 127.0.0.1 --port 8000
``` Open http://127.0.0.1:8000.

The dashboard displays bundled fixture inventory, a navigable one-hop import graph and persisted evidence. Select a stored coverage report in the evidence explorer and choose **Inspect report in dependency graph**. The measured gap fixture highlights `divide`, explains its ranking, shows missed lines/branches and links the static boundary proposal. Click incoming/outgoing module references to inspect related modules and test symbols. A module without measurement is explicitly unknown; imported or static repository reports do not inherit trusted fixture coverage. AST-span coverage includes the function declaration and is not evidence of behavior or correctness. The reproduction command only runs bundled trusted source. No API accepts executable code, repository URLs or filesystem paths. This is a local-only unauthenticated prototype, not a hosted service. Do not expose it publicly. The UI uses plain HTML/JS as an interim dependency-light foundation, not the planned React frontend. Chromium acceptance tests exercise the local UI with mocked GitHub ingestion; live remote ingestion, authentication and hardened sandboxing remain pending.
