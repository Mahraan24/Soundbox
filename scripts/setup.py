import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
REQUIREMENTS = ROOT / "requirements.txt"


def run(command: list[str]) -> None:
    print("+", " ".join(str(part) for part in command))
    subprocess.run(command, check=True)


def venv_python() -> Path:
    if sys.platform == "win32":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def main() -> None:
    if sys.version_info < (3, 12):
        raise SystemExit("Soundbox requires Python 3.12 or newer.")

    if shutil.which("uv"):
        run(["uv", "sync"])
        print("\nDone. Run:")
        print("  uv run python src/main.py")
        print("  uv run streamlit run streamlit_app.py")
        print("  uv run pytest")
        return

    if not VENV.exists():
        run([sys.executable, "-m", "venv", VENV])

    python = venv_python()
    pip_check = subprocess.run([python, "-m", "pip", "--version"], capture_output=True)
    if pip_check.returncode != 0:
        run([python, "-m", "ensurepip", "--upgrade"])
    run([python, "-m", "pip", "install", "--quiet", "--upgrade", "pip"])
    run([python, "-m", "pip", "install", "--quiet", "-r", str(REQUIREMENTS)])

    print("\nDone. Run:")
    print(f"  {python} src/main.py")
    print(f"  {python} -m streamlit run streamlit_app.py")
    print(f"  {python} -m pytest")


if __name__ == "__main__":
    main()