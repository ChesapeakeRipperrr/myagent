"""Quest 01: build env.json from real environment values (nothing hand-typed).

Sources:
  python_version    -> sys.version_info / sys.version
  python_executable -> sys.executable
  platform          -> platform.system() + platform.release() (cross-checked with win32_ver)
  shell             -> subprocess: $PSVersionTable (PS edition/PSHOME decides Windows PowerShell vs pwsh)
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from pathlib import Path


def get_python_version() -> str:
    v = sys.version_info
    return f"{v.major}.{v.minor}.{v.micro}"


def get_python_executable() -> str:
    return sys.executable


def get_platform() -> str:
    # platform.system() == 'Windows', platform.release() == '11' on this box
    return f"{platform.system()} {platform.release()}"


def get_shell() -> str:
    """Ask the shell that run_shell actually uses for its real version."""
    pshome = os.environ.get("PSHOME", "")
    cmd = "powershell" if "WindowsPowerShell" in pshome or not pshome else "pwsh"
    name = "Windows PowerShell" if cmd == "powershell" else "PowerShell"
    try:
        out = subprocess.run(
            [cmd, "-NoProfile", "-NonInteractive", "-Command",
             "'{0}|{1}' -f $PSVersionTable.PSVersion.ToString(), $PSVersionTable.PSEdition"],
            capture_output=True, text=True, timeout=60,
        )
        raw = out.stdout.strip()
        if "|" in raw:
            ver, edition = raw.split("|", 1)
            parts = ver.split(".")
            return f"{name} {parts[0]}.{parts[1]} ({edition.strip()})"
    except Exception as exc:  # pragma: no cover - fall back to env evidence
        print(f"[warn] shell probe failed: {exc}", file=sys.stderr)
    return f"{name} (PSHOME={pshome or os.environ.get('COMSPEC', 'unknown')})"


def main() -> int:
    env = {
        "python_version": get_python_version(),
        "python_executable": get_python_executable(),
        "platform": get_platform(),
        "shell": get_shell(),
    }
    Path("env.json").write_text(
        json.dumps(env, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(env, indent=2, ensure_ascii=False))
    print("\n[detail] sys.version:", sys.version)
    print("[detail] platform.win32_ver():", platform.win32_ver())
    print("[detail] platform.version():", platform.version())
    return 0


if __name__ == "__main__":
    sys.exit(main())
