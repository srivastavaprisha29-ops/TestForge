from testforge.isolation import command, run_fixture
from unittest.mock import patch

def test_policy(tmp_path):
    args=command(tmp_path)
    for flag in ("--network=none","--read-only","--cap-drop=ALL","--security-opt=no-new-privileges","--user=65534:65534","--memory=256m","--pids-limit=64","--pull=never"):
        assert flag in args
    assert any(x.endswith("target=/work,readonly") for x in args)

def test_missing_runtime():
    with patch("testforge.isolation.subprocess.run",side_effect=FileNotFoundError):
        assert run_fixture()["status"]=="inconclusive"
