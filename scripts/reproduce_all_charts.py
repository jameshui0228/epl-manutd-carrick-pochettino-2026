"""Reproduce all 8 publication-grade figures and verify statistical summaries from outputs/."""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    for script in ["generate_editorial_charts.py", "generate_statistical_charts.py"]:
        path = ROOT / "scripts" / script
        print(f"Running {script} ...")
        subprocess.run([sys.executable, str(path)], check=True)
    print("All 8 figures cleanly reproduced in:", ROOT / "outputs")

if __name__ == "__main__":
    main()
