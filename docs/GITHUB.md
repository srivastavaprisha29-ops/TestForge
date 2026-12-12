# Public repository analysis

POST /api/github with JSON owner, repo and branch name or full lowercase 40-character commit SHA. The local server requests only api.github.com, reads the pinned commit tree and regular Python blobs, checks Git blob hashes and size limits, and performs static analysis. No target code is executed. Limits: 100 Python files, 2 MB decoded source, 8 MB per HTTP response. Truncated trees fail closed. No private repository credentials, public hosting. Network requests are synchronous and unauthenticated; GitHub rate limits apply. Mocked integration tests do not establish live GitHub availability.

Branch references resolve once to a full SHA. Dependency edges are syntactic candidates; boundary proposals require independent expected outputs.
