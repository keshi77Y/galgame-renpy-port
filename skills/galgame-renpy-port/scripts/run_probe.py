"""Run a synthetic transition model in a disposable SDK project."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from check_port import ASSETS, check_steps, read, validate_steps


def prepare(root, tool):
    game = root / "game"
    game.mkdir()
    shutil.copyfile(ASSETS / "probe.rpy", game / "script.rpy")
    if os.name == "nt":
        cmd = [tool / "lib/py3-windows-x86_64/python.exe", "-B", tool / "renpy.py"]
    else:
        cmd = [tool / "renpy.sh"]
    return game, [*cmd, root, "lint"]


def run(tool):
    contract = read(ASSETS / "contract.json")
    keys = [row[0] for row in validate_steps(contract)]
    with TemporaryDirectory(prefix="vn-probe-") as folder:
        root = Path(folder).resolve()
        base, cmd = prepare(root, tool.resolve())
        (base / "input.json").write_text(json.dumps(keys), encoding="utf-8")
        env = os.environ.copy()
        for var in list(env):
            if var.startswith(("RENPY_", "GODOT_", "PYTHON")):
                del env[var]
        for name in ("APPDATA", "LOCALAPPDATA", "RENPY_PATH_TO_SAVES", "RENPY_LOG_BASE",
                     "HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
            (root / name).mkdir()
            env[name] = str(root / name)
        env.update(TEMP=str(root), TMP=str(root), TMPDIR=str(root), SDL_AUDIODRIVER="dummy",
                   SDL_VIDEODRIVER="dummy", RENPY_DISABLE_SOUND="1", RENPY_DISABLE_JOYSTICK="1")
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=45,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        target = base / "result.json"
        if proc.returncode or not target.exists():
            tail = (proc.stdout + proc.stderr).decode("utf-8", "replace")[-1500:]
            raise ValueError(f"probe failed (exit {proc.returncode}): {tail}")
        actual = read(target)
        errors = check_steps(contract, actual)
        print(json.dumps(actual))
        print(f"{len(keys)} steps, {len(errors)} differences", file=sys.stderr)
        for err in errors:
            print(err, file=sys.stderr)
        return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--renpy-sdk", required=True, type=Path, dest="tool")
    try:
        sys.exit(run(parser.parse_args().tool))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
