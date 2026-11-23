from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable

SERVICES = [
    ("AI Judiciary Portal", ROOT, ROOT / "portal.py", 8501, {}),
    ("JusticeLink AI", ROOT / "JusticeLink-AI", ROOT / "JusticeLink-AI" / "src" / "justicelink" / "app.py", 8502,
     {"PYTHONPATH": str(ROOT / "JusticeLink-AI" / "src") + os.pathsep + os.environ.get("PYTHONPATH", "")}),
    ("CrimeVision AI", ROOT / "CrimeVision-AI", ROOT / "CrimeVision-AI" / "app.py", 8503, {}),
]

processes: list[tuple[str, subprocess.Popen]] = []

def stop_all() -> None:
    for name, proc in reversed(processes):
        if proc.poll() is None:
            print(f"Stopping {name}...")
            proc.terminate()
    for _, proc in reversed(processes):
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()

def main() -> int:
    print("\nStarting AI Judiciary integrated platform...\n")
    for name, cwd, script, port, extra_env in SERVICES:
        env = os.environ.copy()
        env.update(extra_env)
        cmd = [PYTHON, "-m", "streamlit", "run", str(script),
               "--server.port", str(port), "--server.headless", "true",
               "--browser.gatherUsageStats", "false"]
        try:
            proc = subprocess.Popen(cmd, cwd=str(cwd), env=env)
        except Exception as exc:
            print(f"Could not start {name}: {exc}")
            stop_all()
            return 1
        processes.append((name, proc))
        print(f"  {name}: http://127.0.0.1:{port}")
        time.sleep(1.5)
        if proc.poll() is not None:
            print(f"  ERROR: {name} exited during startup (exit code {proc.returncode}).")
            stop_all()
            return 1

    print("\nAll services launched. Opening the shared homepage...")
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:8501")
    print("Keep this terminal open while using the platform. Press Ctrl+C to stop all services.")
    try:
        while True:
            for name, proc in processes:
                if proc.poll() is not None:
                    print(f"WARNING: {name} stopped (exit code {proc.returncode}).")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nShutdown requested.")
    finally:
        stop_all()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
