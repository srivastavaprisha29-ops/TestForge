"""Generate local benchmark evidence without a network service."""
from pathlib import Path
from testforge.benchmark import benchmark
from testforge.evidence import save

if __name__ == "__main__":
    print(save(benchmark(), Path(__file__).resolve().parents[1] / "evidence"))
