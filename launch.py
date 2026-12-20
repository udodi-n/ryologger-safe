"""Create/use the project-local virtual environment and launch the demo."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

PROJECT_DIR = Path(__file__).resolve().parent
VENV_DIR = PROJECT_DIR / ".venv"
BIN_DIR = VENV_DIR / ("Scripts" if os.name == "nt" else "bin")
CANDIDATES = [BIN_DIR / "python.exe", BIN_DIR / "python", BIN_DIR / "python3"]
APP = PROJECT_DIR / "app.py"


def find_venv_python():
    return next((path for path in CANDIDATES if path.is_file()), None)


def ensure_venv_python():
    interpreter = find_venv_python()
    if interpreter is not None:
        return interpreter

    # A venv can be moved or partially created. Rebuild only this local venv.
    if VENV_DIR.exists():
        shutil.rmtree(VENV_DIR)
    print(f"Creating project-local virtual environment: {VENV_DIR}", flush=True)
    subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    interpreter = find_venv_python()
    if interpreter is None:
        raise RuntimeError(f"Could not find Python inside {VENV_DIR}")
    return interpreter


def main():
    interpreter = ensure_venv_python()
    # Run the visible demo in the foreground and pass its exit status through.
    result = subprocess.run([str(interpreter), str(APP)], cwd=PROJECT_DIR)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
