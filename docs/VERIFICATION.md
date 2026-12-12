# Independent verification prototype

Run python -m testforge.verification after installing the pinned development dependencies.

The explicit fixture contract supplies integer input/output cases. A separately maintained reference implementation must pass before mutation results are considered. The defective implementation must fail a collected oracle test. JUnit XML distinguishes assertion failures from collection errors, skips and incomplete execution. Source, test and oracle hashes are recorded. The mutation score excludes inconclusive executions and does not establish general correctness; equivalent mutants are not identified yet.

Only bundled trusted fixtures are supported. Temporary directories and timeouts are not a security sandbox. No external repository or AI-generated code should be passed to the internal executor. The initial mutation operators invert comparison boundaries/equality; broader operators, artifact persistence and independent benchmark datasets remain pending.
