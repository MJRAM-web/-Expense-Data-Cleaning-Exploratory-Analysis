"""Run classification, regression, separate walkthrough and boundary tests."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(script):
    print(f"\n===== {script} =====", flush=True)
    subprocess.run([sys.executable, str(HERE / script)], check=True, cwd=ROOT)


def main():
    run(Path("classification.py"))
    run(Path("regression.py"))
    run(Path("walkthrough/sample_walkthrough.py"))
    run(Path("boundary_tests.py"))
    print("\nAll Week 03 tasks completed successfully.")


if __name__ == "__main__":
    main()
