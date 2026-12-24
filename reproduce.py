"""Regenerate the synthetic results without overwriting the reference data."""
import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    expected = read(ROOT / "expected.csv")
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "predict.py"
        shutil.copyfile(ROOT / script.name, script)
        subprocess.run([sys.executable, str(script)], check=True, stdout=subprocess.DEVNULL)
        actual = read(script.with_name("results.csv"))
    if len(actual) != 408 or len(expected) != 408:
        raise SystemExit(f"Expected 408 data rows, got {len(actual)} and {len(expected)}")
    for line, (new, ref) in enumerate(zip(actual, expected), 2):
        if new != ref:
            raise SystemExit(f"Mismatch on CSV line {line}: {new} vs {ref}")
    hits = {(r["case"], int(r["pairs"]), int(r["bits"]), int(r["entries"])):
            int(r["correct"]) for r in actual}
    if len(hits) != 408:
        raise SystemExit("Duplicate experimental conditions")
    for case, target in (("AB", 3), ("BA", 5)):
        first = next((m for m in range(17) if hits[case, m, 2, 64] < hits[case, m, 1, 128]), None)
        if first != target:
            raise SystemExit(f"{case}: first crossover at {first}, expected {target}")
    print("PASS: 408 rows; AB crossover = 3; BA crossover = 5")


if __name__ == "__main__":
    main()
