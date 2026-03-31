from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"


def main() -> None:
    env = os.environ.copy()
    backend_process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--reload",
        ],
        cwd=BACKEND_DIR,
        env=env,
    )

    try:
        subprocess.run(["npm", "ci", "--no-audit", "--no-fund"], cwd=FRONTEND_DIR, env=env, check=True)
        frontend_process = subprocess.Popen(
            ["npm", "exec", "vite", "--", "--host", "127.0.0.1", "--port", "5173"],
            cwd=FRONTEND_DIR,
            env=env,
        )
    except Exception:
        _terminate_process(backend_process)
        raise

    try:
        while True:
            backend_code = backend_process.poll()
            frontend_code = frontend_process.poll()
            if backend_code is not None:
                raise SystemExit(backend_code)
            if frontend_code is not None:
                raise SystemExit(frontend_code)
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        _terminate_process(frontend_process)
        _terminate_process(backend_process)


def _terminate_process(process: subprocess.Popen[bytes | str]) -> None:
    if process.poll() is not None:
        return

    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


if __name__ == "__main__":
    main()
