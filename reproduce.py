"""Reproduce the two finite checks and verify that an injected error is caught."""
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def run(*args, expect_error=False):
    proc = subprocess.run(
        [sys.executable, "-I", "-O", *args], cwd=ROOT,
        capture_output=True, text=True, check=False,
    )
    if expect_error:
        marker = "ValueError: ('mismatch', 3, 7, 2, 3)"
        if proc.returncode != 1 or not proc.stderr.rstrip().endswith(marker):
            raise SystemExit("Fault test did not produce the expected error.\n" + proc.stderr)
    elif proc.returncode != 0:
        raise SystemExit(proc.stderr or f"Unexpected exit code {proc.returncode}")
    return proc.stdout


if __name__ == "__main__":
    actual = run("verify.py") + run("structural.py")
    expected = (ROOT / "expected.txt").read_text(encoding="utf-8")
    print(actual, end="")
    if actual != expected:
        raise SystemExit("Output differs from expected.txt")
    run("verify.py", "--max-n", "3", "--corrupt", expect_error=True)
    print("PASS: both reports match and the injected fault was detected.")
