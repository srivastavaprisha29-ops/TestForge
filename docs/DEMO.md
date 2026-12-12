# First vertical slice

Run from the repository root:

```sh
python -m pip install pytest==8.3.5
python -m pytest -q
python -m testforge.demo
```

The fixture intentionally returns the wrong discount at quantity 10. Its explicit specification supplies the expected result. The demo creates a regression test and records the failure, source hash and test hash. This is a fixed trusted fixture, not a general gap detector or sandbox. The subprocess has a timeout but is not a security boundary. External repository execution is not supported. Coverage measurement, generalized candidate generation, independent mutation verification and hardened isolation remain pending.
