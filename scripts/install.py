#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time


PACKAGE = Path(__file__).resolve().parents[1] / "current"


def switch_layout(name, home):
    environment = {**os.environ, "HERDR_APP_HOME": str(home)}
    command = ["herdr-app", "do", "layout.switch", json.dumps({"name": name})]
    subprocess.run(command, env=environment, check=True, timeout=5)
    for _ in range(20):
        result = subprocess.run(["herdr-app", "status"], env=environment,
                                check=True, capture_output=True, text=True, timeout=5)
        status = json.loads(result.stdout)
        if status.get("layout") == name and not status.get("errors"):
            print(f"Active layout: {name}.")
            return
        time.sleep(0.25)
    raise SystemExit(f"Herdr did not load {name} cleanly. Inspect `herdr-app status`.")


def main():
    parser = argparse.ArgumentParser(description="Install the Herdr Neural Network theme with backups.")
    parser.add_argument("--switch", action="store_true", help="Switch the running Herdr window after installation")
    args = parser.parse_args()
    name = json.loads((PACKAGE / "manifest.json").read_text())["layout"]
    home = Path(os.environ.get("HERDR_APP_HOME", Path.home() / ".config/herdr-app")).expanduser().absolute()
    layout = PACKAGE / "layouts" / f"{name}.json"
    if not layout.is_file() or not (PACKAGE / "mods").is_dir():
        parser.error(f"Incomplete package: {PACKAGE}")
    json.loads(layout.read_text())
    if (home / "backups").is_symlink():
        parser.error(f"Refusing backup symlink: {home / 'backups'}")
    paths = [layout, *sorted((PACKAGE / "mods").rglob("*"))]
    paths = [path for path in paths if path.is_file() and path.suffix != ".error"
             and not any(part.startswith(".") or part == "__pycache__" for part in path.relative_to(PACKAGE).parts)
             and path.name not in ("gpui-kit.d.ts", "jsconfig.json")]
    updates = []
    for path in paths:
        relative = path.relative_to(PACKAGE)
        target = home / relative
        if path.is_symlink():
            parser.error(f"Refusing source symlink: {path}")
        for parent in (target, *target.parents):
            if parent.is_symlink():
                parser.error(f"Refusing destination symlink: {parent}")
            if parent == home:
                break
        if target.exists() and not target.is_file():
            parser.error(f"Not a regular file: {target}")
        if not target.exists() or target.read_bytes() != path.read_bytes():
            updates.append((path, target, relative))
    backup = None
    if any(target.exists() for _, target, _ in updates):
        (home / "backups").mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="neural-network-theme-", dir=home / "backups"))
        for _, target, relative in updates:
            if target.exists():
                saved = backup / relative
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, saved)
    for path, target, _ in updates:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    print(f"Installed {name}: {len(updates)} files updated in {home}.")
    if backup:
        print(f"Previous files: {backup}")
    if args.switch:
        switch_layout(name, home)
    else:
        print(f"Switch with: herdr-app do layout.switch '{{\"name\":\"{name}\"}}'")


if __name__ == "__main__":
    main()
