# TestForge

**AI-assisted software testing with independent verification.**

TestForge connects to a GitHub repository, maps code and test coverage, identifies risky or insufficiently tested behavior, proposes targeted tests, executes them in an isolated environment, and produces reproducible evidence of findings.

> **Project status:** Local trusted-fixture prototype. Static inventory, defect reproduction, coverage, differential/mutation verification and mocked dashboard assessment passed CI. Repeated measured gap evidence passed CI. External execution remains disabled.

## Why TestForge?

AI-generated code may compile and pass generated tests while still being incorrect. Tests can reflect the same mistaken assumptions as the code they assess. TestForge treats LLM-generated tests as hypotheses, not proof, and validates them against independent behavioral oracles, mutation testing, and reproducible execution.

## Goals

1. Understand a repository's source structure and existing tests using language-aware parsing.
2. Build an evidence-backed map of behaviors, coverage gaps, and change risk.
3. Propose targeted unit, integration, API, and browser tests.
4. Execute untrusted code in constrained, disposable sandboxes.
5. Verify results against independently established assertions, specifications, differential behavior, property-based checks, and mutation outcomes.
6. Generate minimal reproduction instructions and regression test cases.
7. Report findings with traceable evidence and explicit uncertainty; optionally comment on GitHub pull requests.

## Initial scope

- **First-class language:** Python (AST, pytest, coverage.py, Hypothesis, mutmut or an equivalent mutation engine).
- **Next language:** TypeScript/JavaScript (TypeScript compiler API or tree-sitter, Vitest, Playwright).
- **Backend:** Python, FastAPI, PostgreSQL, background worker/queue.
- **Frontend:** React, TypeScript, Vite, diagram-first dashboard.
- **Integrations:** GitHub API and GitHub Actions checks.
- **Execution:** Docker-based isolated runners, later stronger sandboxing where required.
- **AI:** Optional model-provider adapter with a no-paid-API deterministic baseline.

## Safety and verification

Repository contents, issues, and generated code are **untrusted input**. No repository or LLM instruction may override the execution policy. Begin with trusted local demo repositories; do not run arbitrary public repositories in an unrestricted container. Enforce network egress limits, resource quotas, timeouts, filesystem isolation, and secret redaction. Do not silently send private repository contents to external AI providers.

A *pass* means only that a particular test passed in a recorded environment. A *verified finding* requires a reproducible failure, source/commit traceability, and an independent oracle or validated mutation. Coverage percentage alone is not a correctness metric.

## Development plan

See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for phases, architecture, acceptance criteria, research protocol, and release gates.

## Initial milestone

Deliver an end-to-end Python repository assessment on a deliberately flawed fixture: ingest a repo, inventory functions and existing tests, identify a seeded untested behavior, generate a test, execute it safely, reproduce the seeded fault, and produce an evidence report.

## Status

- [x] Problem statement and scope defined
- [x] Implementation plan documented
- [ ] Scaffolding and CI
- [ ] Python code/test inventory
- [ ] Coverage and risk graph
- [ ] Test proposal engine
- [ ] Isolated executor
- [ ] Independent verification
- [ ] Frontend dashboard
- [ ] GitHub PR integration
- [ ] External benchmarking
- [ ] v1.0.0 release

**Maintainer:** Prisha Srivastava

See [assessment instructions](docs/ASSESSMENT.md) for the coverage demonstration.

See [verification instructions](docs/VERIFICATION.md).

## Local dashboard

See [local application instructions](docs/LOCAL_APP.md). The local dashboard supports navigating candidate import relationships, inspecting functions/tests, and reopening trusted coverage evidence. For public repositories, analysis is static and coverage remains unknown.
