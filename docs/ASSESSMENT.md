# Coverage and boundary analysis

Install pytest==8.3.5 and coverage==7.6.12, then run python -m testforge.coverage_demo.

The trusted fixture deliberately achieves full measured coverage despite a boundary defect. Static comparison analysis proposes neighboring integer inputs; the fixture specification provides the expected result. Coverage gaps are measured separately from semantic risk. Import lists are syntactic references, not a resolved dependency graph. External execution remains disabled.
