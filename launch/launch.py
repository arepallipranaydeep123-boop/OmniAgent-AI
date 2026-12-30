import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

DASHBOARD = ROOT / "movies" / "frontend" / "unified_app.py"


def main():

    print("=" * 50)
    print("         OMNIAGENT AI v1.0.0")
    print("=" * 50)

    os.chdir(ROOT)

    if not DASHBOARD.exists():
        print("Error: unified_app.py not found.")
        return 1

    if not (ROOT / ".env").exists():
        print("Error: .env file not found.")
        print("Configure your API keys first.")
        return 1

    print("Starting OmniAgent AI...")
    print("Dashboard: http://127.0.0.1:8501")

    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(DASHBOARD),
        "--server.address",
        "127.0.0.1",
        "--server.port",
        "8501"
    ]

    try:
        return subprocess.call(command)

    except KeyboardInterrupt:
        print("\nOmniAgent AI stopped.")
        return 0

    except OSError as error:
        print("Unable to launch dashboard:", error)
        return 1


if __name__ == "__main__":
    sys.exit(main())