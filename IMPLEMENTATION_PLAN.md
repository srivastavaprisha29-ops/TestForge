# TestForge — Implementation Plan (v1.0)

**Status:** Specification only. All feature milestones are pending until built and tested.
**Mission:** A repository-aware testing engine that produces independently verified, reproducible evidence about software behavior, especially AI-generated changes.

## Product boundary

**In:** GitHub repository analysis, code and dependency mapping, test gap detection, test generation, constrained execution, mutation and behavioral-oracle validation, bug reproduction, regression tracking, CI/PR reporting, evidence dashboards.

**Out of scope for v1:** General code-writing agents, automatic merging of AI changes, production penetration testing, uncontrolled execution of public code, arbitrary language support, autonomous deployment, claims of bug-free software.

## Target user workflow

1. Connect a repository via GitHub API or paste a public URL.
2. Select branch/commit and assessment scope.
3. Inspect a diagram of modules, functions, tests, and risk hotspots.
4. See existing test inventory, line/branch coverage where available, and explicit unknowns.
5. Choose test proposals with evidence of what gap they target.
6. Run in a constrained ephemeral environment.
7. Inspect pass/fail, logs, traces, mutations, and independent oracle results.
8. Export reproducible test cases and a signed/hash-addressed evidence manifest.
9. For authorized projects, attach findings to a pull request without auto-merging.

## Architecture

- `apps/web`: React + TypeScript + Vite dashboard, graph viewer, findings timeline, test trace explorer.
- `services/api`: FastAPI, typed request validation, auth boundary, assessment/run APIs.
- `packages/core`: common schemas, content hashing, finding states, severity and evidence models.
- `packages/analyzers/python`: Python AST, imports/call graph, pytest discovery, coverage adapters.
- `packages/analyzers/typescript`: second-stage TypeScript analysis and Vitest/Playwright integration.
- `packages/generation`: deterministic templates, property-based candidate generation, optional LLM provider.
- `packages/oracles`: specification assertions, metamorphic properties, differential baseline, mutation verification.
- `services/runner`: job queue + sandbox lifecycle, resource quotas, artifacts, audit trail.
- `integrations/github`: repository ingestion, installation permissions, PR checks/comments.
- `benchmarks/fixtures`: licensed fixtures with seeded known defects and held-out fixes.
- `docs`: design decisions, threat model, benchmark protocol, troubleshooting.

**Data flow:** GitHub snapshot -> content-addressed commit checkout -> parser and test inventory -> risk/coverage map -> candidate test -> security gate -> isolated execution -> independent oracle/mutation evaluation -> evidence report -> dashboard/optional PR check.

**Main entities:** Repository, Snapshot, Symbol, TestCase, CoverageRecord, RiskFinding, CandidateTest, Execution, Oracle, Mutation, EvidenceArtifact, Assessment.

## Milestones and acceptance gates

### M0 — Repository foundation

**Build:** monorepo directories, license, contributing guide, Python/Node lockfiles, pre-commit tooling, ruff/pytest/mypy, TS lint/typecheck, GitHub Actions CI, sample fixtures, local startup scripts.

**Acceptance:** clean checkout installs with documented commands; CI executes lint, type checking and tests; offline demo command runs without paid APIs; no credentials committed.

### M1 — Python code intelligence

**Build:** Python AST symbol extractor, import graph, function/class inventory, pytest test discovery, code-to-test references with provenance, static complexity/risk heuristics, snapshot hashes.

**Acceptance:** exact expected symbol/module counts for fixtures; malformed files handled with explicit errors; deterministic output on repeated runs; analysis itself does not execute repository code.

### M2 — Coverage and gap engine

**Build:** import coverage.py branch/line coverage; connect coverage lines to AST symbols; rank uncovered changed functions and important behavior. Mark inference vs measurement distinctly.

**Acceptance:** seeded uncovered function reliably flagged; measured coverage reproducible; ranking outputs explain their inputs; never equate a coverage percentage with correctness.

### M3 — Candidate test creation

**Build:** deterministic baseline for boundary/error/input-class cases; Hypothesis-based property candidates; optional AI adapter for test proposals; static validation and deduplication; require explicit test intent and oracle source.

**Acceptance:** target fixture generates a syntactically valid, relevant pytest case; no unsupported assertion is marked independently verified; deterministic mode works without external AI.

### M4 — Safe execution and artifacts

**Build:** ephemeral constrained Docker runner with read-only source, network disabled by default, non-root user, CPU/memory/process/time limits, limited writable scratch, no host Docker socket or ambient credentials, log redaction, hashed artifacts.

**Acceptance:** sandbox escapes and prohibited network/secret access are tested; timeouts and resource exhaustion fail closed; repeated runs record exact commit, inputs, runtime image, test and output hashes. **Important:** Docker alone is not an adequate security boundary for arbitrary hostile code; remote untrusted execution remains disabled until threat-model review and stronger isolation.

### M5 — Independent verification

**Build:** explicit oracle provenance and confidence tiers, differential run against reference behavior, metamorphic invariants where justified, mutation-test scoring and surviving mutant inspection, counterexample minimization.

**Acceptance:** curated seeded bugs are detected with independently justified assertions; intentionally incorrect AI-generated tests are rejected or labeled unsupported; no circular validation from the same model-generated expectation.

### M6 — Reproduction and regression

**Build:** minimal reproduction bundle, failure classification, flaky-test repeat protocol, regression test export, baseline-vs-head comparison.

**Acceptance:** a new checkout can reproduce a seeded defect from a documented command; flaky results marked inconclusive; every finding links to immutable evidence.

### M7 — Product UI

**Build:** polished responsive dashboard with architecture graph, risk hotspots, test coverage overlays, interaction between modules/functions/tests, execution timeline, failure traces, evidence drilldown, phone-friendly visual summaries.

**Acceptance:** user can reach a finding and reproduce it without reading raw JSON; keyboard navigation and mobile layouts work; UI never claims verification without artifact support.

### M8 — GitHub integration and CI

**Build:** least-privilege GitHub integration, commit/PR assessment, opt-in comments/status checks, cancellation and rate limiting; no auto-merge.

**Acceptance:** check points to exact commit; authorized PRs show report links; retries are idempotent; no unauthorized access to private repos.

### M9 — Evaluation and release

**Build:** benchmark harness on licensed projects and defect fixtures, held-out set, deterministic run registry, generated-test comparison, manual reviewer rubric, security audit, docs, versioned release.

**Acceptance:** benchmark reproducible with declared environment and dataset hashes; false positives and false negatives reported; regression gates pass; production deployment and mobile acceptance verified before v1.0.0.

## Research/evaluation protocol

**Question:** Do repository-aware candidate tests with independent oracles and mutation feedback find more real defects than standard coverage-guided or raw LLM-generated tests at an equivalent execution budget?

**Baselines:**
1. Existing repository suite only.
2. Coverage-prioritized random/boundary test generation.
3. LLM-only test generation with no independent validation.
4. TestForge pipeline (same token/time/execution budget).

**Measures:** seeded/real defect recall, precision of verified findings, mutation score, test validity, flaky rate, reproduction success, cost per verified defect, run time, generalization across projects.

Split fixture/project families into development and held-out evaluation sets. Record prompt, model version, seeds, repository commit, dependencies, oracle source, and runtime image digest. Do not report performance claims before experiments.

## Release quality rules

A milestone is not complete until code exists, tests run, CI passes, and outputs are independently inspected. Distinguish implemented, locally tested, CI verified, deployed, and physically/user verified. Preserve failing tests and mark blockers. Continue unrelated tasks when a single item is blocked. Consolidate the user's manual steps rather than interrupting each batch.

**Next implementation** always means: inspect current main, select the highest-impact independent work, implement it, integrate and test it, check CI/PR state, update this plan, and plainly report any manual/permission blockers. Do not repeat stale blockers instead of progressing.

## Manual-intervention register

- **Currently:** none for initial local-first development; public URL mode and fixtures can work without tokens.
- **Later:** GitHub App installation/permissions for private repositories, secrets for optional hosted inference, sandbox hosting/deployment configuration, and final browser/mobile acceptance.
- Never claim these steps are complete without verification.

## First vertical slice (priority)

Seed a Python fixture with a deterministic boundary defect; inventory source and existing pytest suite; measure coverage; identify the untested branch; propose a grounded regression test; execute in a constrained local runner; verify the failing assertion against the fixture specification; export a reproduction report and artifacts. This working slice precedes expansion to more languages or decorative features.

## Execution update — batch 03

Initial inventory, defect demo, coverage and boundary analysis passed CI. Differential oracle verification, comparison mutations, JUnit evidence and CI artifact export added; latest CI pending. M0–M6 remain partial; external execution remains disabled.

## Execution update — batch 04

Batch 03 passed CI. Three curated defect fixtures, baseline comparison, content-addressed evidence and corruption checks added. Latest CI pending. No equal-budget or held-out claims; sandbox and API pending.

## Execution update — batch 05

Batch 04 passed CI. Local read-only FastAPI endpoints, evidence explorer, source inventory UI and API tests added. Plain HTML is interim; remote ingestion, browser verification, auth and hardened execution remain pending. Latest CI pending.

## Execution update — batch 06

Batch 05 passed CI. Public commit-pinned Python ingestion, blob verification, bounded static analysis and dashboard submission added. Mocked GitHub tests pending CI; live ingestion, browser testing and sandbox remain unverified.

## Execution update — batch 07

Batch 06 passed CI. Branch resolution, candidate dependency edges and oracle-required boundary proposals integrated. Latest CI pending. No AI or sandbox claims.

## Execution update — batch 08

Batch 07 passed CI. Trusted-fixture Docker runner, resource restrictions and CI smoke test added. Hostile execution remains disabled; lifecycle cleanup, stronger isolation and image digest pinning pending. Latest CI pending.

## Execution update — batch 09

Batch 08 passed CI. Named container cleanup and structured proposal validation against independent integer oracles added. No model provider connected; cleanup is best effort. Latest CI pending.

## Execution update — batch 10

Batch 09 passed CI. Optional OpenAI proposal adapter, deterministic fallback and mocked provider tests added. No live credentials or external execution enabled. Latest CI pending.

## Execution update — batch 11

Batch 10 passed CI. Equal assertion budget pilot compares seeded random and diversity selection on curated trusted fixtures. AI comparison and held-out corpus pending. Latest CI pending.

## Execution update — batch 12

Batch 11 passed CI. Static assessment now persists content-addressed evidence and exposes summary and evidence selection in dashboard. API workflow tests use mocked ingestion. Browser and live verification pending.

## Execution update — batch 13

Batch 12 passed CI. Added mobile Chromium acceptance with mocked GitHub ingestion and real local API; static PR report artifact on existing unprivileged pull_request CI. No PR comments or external execution service. Latest CI pending.

## Execution update — batch 14

Batch 13 failed browser installation because ubuntu-latest resolved to unsupported Ubuntu 26.04. Pinned CI to Ubuntu 24.04, preserved Chromium gate, added desktop overflow check and responsive layout hardening. Static PR report smoke runs on push too. Pinned fixture base image to digest observed in successful batch 13 build. All changes await CI; original acceptance gates remain authoritative.

## Execution update — batch 15

Batch 14 passed CI. Added function-span coverage mapping, nested-function attribution, explicit unknown status and explainable ranking (2 per missing line, 3 per missing branch, 1 per changed file). Integrated into trusted coverage demo. Synthetic mapping tests added; actual uncovered-function measurement and source revision binding remain pending. Latest CI pending.

## Execution update — batch 16

Batch 15 passed CI. Added trusted uncovered-function fixture, repeated real coverage measurements, source/test SHA-256 binding, mismatch rejection and CI evidence export. M2 acceptance pending new CI and evidence inspection. Binding applies to bundled fixture only, not arbitrary imported coverage reports.

## Execution update — batch 17

Batch 16 CI run [50710735068](https://github.com/srivastavaprisha29-ops/TestForge/actions/runs/50710735068) passed. Downloaded artifact 17399554471, verified archive SHA-256 against GitHub metadata, and inspected the measured report: divide had three missed lines (6–8), two missed branches (6→7, 6→8), score 12; add had zero missing lines and score 0. M2's trusted-fixture acceptance gate passed; arbitrary coverage import and changed-revision integration remain outside this evidence.

Added content-addressed export for reproducible trusted coverage; navigable candidate-import graph with incoming/outgoing nodes, function and test drilldown, measured module/function coverage, missing branches/lines, score rationale and matching boundary proposals (oracle still required). Static assessments keep coverage unknown. Browser test exercises nonempty graph navigation and switches between measured and static reports. M7 remains partial (full architecture graph, trace/reproduction UI, planned React/TypeScript frontend and live acceptance pending). New CI pending.
