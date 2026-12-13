# Trusted fixture container runner

Build: docker build -t testforge-fixture:local sandbox
Run: python -m testforge.isolation

The container uses a non-root user, no network, read-only root and fixture mount, dropped capabilities, no-new-privileges, bounded memory, CPU and process count. Only bundled fixtures are accepted. Docker shares the host kernel and is not a sufficient hostile-code sandbox. The subprocess timeout does not guarantee container cleanup; explicit lifecycle supervision is still required before external execution. Exit status is a smoke signal, not independent assertion evidence. No external repository execution is enabled. The image base tag is not digest-pinned yet.

Named containers now receive explicit forced removal on client failure or timeout. Cleanup failures are reported; daemon races and outages still prevent a guarantee. External execution remains disabled.
