import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]

load_dotenv(ROOT / ".env")

packages = {
    "Groq": "groq",
    "LangGraph": "langgraph",
    "LangChain Groq": "langchain_groq",
    "Streamlit": "streamlit",
    "Playwright": "playwright",
    "Appium": "appium",
    "Selenium": "selenium",
    "Whisper": "faster_whisper",
    "Google API": "googleapiclient",
    "Pillow": "PIL",
    "MSS": "mss",
    "SQLite": "sqlite3",
}

failed = []

print("=" * 50)
print("OMNIAGENT AI - SYSTEM HEALTH CHECK")
print("=" * 50)

print("\nPython:", sys.version.split()[0])
print("Interpreter:", sys.executable)

print("\nChecking Python packages...")

for name, module in packages.items():
    if importlib.util.find_spec(module):
        print(f"[OK] {name}")
    else:
        print(f"[MISSING] {name}")
        failed.append(name)

print("\nChecking environment variables...")

if os.getenv("GROQ_API_KEY"):
    print("[OK] Groq API key configured")
else:
    print("[MISSING] Groq API key")
    failed.append("GROQ_API_KEY")

if os.getenv("YOUTUBE_API_KEY"):
    print("[OK] YouTube API key configured")
else:
    print("[OPTIONAL] YouTube API key")

print("\nChecking external tools...")

for command in ["adb", "appium", "git", "node"]:
    location = shutil.which(command)

    if location:
        print(f"[OK] {command}: {location}")
    else:
        print(f"[NOT FOUND] {command}")

if shutil.which("adb"):
    print("\nConnected Android devices:")

    try:
        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True,
            timeout=10
        )
        print(result.stdout or result.stderr)
    except subprocess.TimeoutExpired:
        print("ADB connection timed out.")

print("\nChecking important files...")

for filename in [
    "movies/frontend/unified_app.py",
    "unified/router.py",
    "unified/graph.py",
    "memory/database.py"
]:
    if (ROOT / filename).exists():
        print(f"[OK] {filename}")
    else:
        print(f"[MISSING] {filename}")
        failed.append(filename)

print("\n" + "=" * 50)

if failed:
    print("Issues found:", ", ".join(failed))
    sys.exit(1)

print("Basic system checks passed.")