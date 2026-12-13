"""Defense-in-depth Docker runner for bundled trusted fixtures only."""
import subprocess
import uuid
import tempfile
from pathlib import Path
from testforge.verification import ROOT, generate_test
import json

IMAGE = "testforge-fixture:local"

def command(directory: Path, name: str = 'testforge-fixture') -> list[str]:
    return ["docker","run","--rm","--name",name,"--pull=never","--network=none",
            "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
            "--user=65534:65534","--memory=256m","--memory-swap=256m",
            "--cpus=0.5","--pids-limit=64","--ulimit","nofile=128:128",
            "--tmpfs","/tmp:rw,noexec,nosuid,nodev,size=32m",
            "--env","PYTHONDONTWRITEBYTECODE=1","--env","PYTEST_DISABLE_PLUGIN_AUTOLOAD=1",
            "--mount",f"type=bind,source={directory.resolve()},target=/work,readonly",
            IMAGE]

def run_fixture(defective: bool = False) -> dict:
    spec = json.loads((ROOT / "spec.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        directory.chmod(0o755)
        (directory/"target.py").write_text((ROOT/("defective.py" if defective else "reference.py")).read_text())
        (directory/"test_oracle.py").write_text(generate_test(spec))
        for p in directory.iterdir(): p.chmod(0o644)
        name = "testforge-" + uuid.uuid4().hex
        try:
            result=subprocess.run(command(directory,name),capture_output=True,text=True,timeout=45)
        except (OSError,subprocess.TimeoutExpired) as exc:
            try:
                cleanup=subprocess.run(["docker","rm","-f",name],capture_output=True,text=True,timeout=15)
                cleaned=cleanup.returncode==0 or "No such container" in cleanup.stderr
            except (OSError,subprocess.TimeoutExpired):
                cleaned=False
            return {"status":"inconclusive","reason":type(exc).__name__,"cleanup_confirmed":cleaned,"container":name}
        return {"status":"pass" if result.returncode==0 else "fail" if result.returncode==1 else "inconclusive",
                "exit_code":result.returncode,"output":(result.stdout+result.stderr)[-16000:]}

if __name__=="__main__":
    reference=run_fixture()
    defective=run_fixture(True)
    print(json.dumps({"reference":reference,"defective":defective},indent=2))
    raise SystemExit(0 if reference["status"]=="pass" and defective["status"]=="fail" else 1)
