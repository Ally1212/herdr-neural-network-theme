#!/usr/bin/env python3
import ast
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "current"
BUILTINS = {"workspace-status", "workspace-chrome", "pane", "menu", "files", "changes", "machine-add"}


def main():
    manifest = json.loads((PACKAGE / "manifest.json").read_text())
    modules = set(manifest["modules"].values())
    errors = []
    layout = json.loads((PACKAGE / "layouts" / f'{manifest["layout"]}.json').read_text())

    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in ("mod", "toast", "terminal_menu") and child not in modules | BUILTINS:
                    errors.append(f"Unknown layout module: {child}")
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(layout)
    for module in modules:
        for required in ("main.js", "mod.json"):
            if not (PACKAGE / "mods" / module / required).is_file():
                errors.append(f"Missing module file: {module}/{required}")
    for path in PACKAGE.rglob("*"):
        if not path.is_file() or path.suffix not in (".js", ".json", ".py", ".svg"):
            continue
        if path.name in ("gpui-kit.d.ts", "jsconfig.json"):
            continue
        text = path.read_text()
        if re.search(r"/Users/|/home/|sk-[A-Za-z0-9]{20,}", text):
            errors.append(f"Potential private data: {path.relative_to(ROOT)}")
        if path.suffix == ".json":
            json.loads(text)
        if path.suffix == ".py":
            ast.parse(text, filename=str(path))
        for imported in re.findall(r'from\s+["\'](\.[^"\']+)["\']', text):
            if not (path.parent / imported).is_file():
                errors.append(f"Missing import in {path.name}: {imported}")
        for module, asset in re.findall(r"mods/([\w-]+)/([^\s\"'`)]+)", text):
            if module in BUILTINS:
                continue
            if module not in modules:
                errors.append(f"Unknown asset module in {path.name}: {module}")
            elif "${" not in asset and not (PACKAGE / "mods" / module / asset).is_file():
                errors.append(f"Missing asset: {module}/{asset}")
    for appearance in ("dark", "light"):
        for state in ("working", "blocked", "done", "idle", "unknown"):
            for extension in (["png", "webp"] if state in ("working", "blocked") else ["png"]):
                asset = PACKAGE / "mods/ziheng-current-status/media" / f"{appearance}-{state}.{extension}"
                if not asset.is_file():
                    errors.append(f"Missing status image: {asset.name}")
    for path in (ROOT / "scripts").glob("*.py"):
        ast.parse(path.read_text(), filename=str(path))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Package check passed: {len(modules)} modules, 14 status images, layout/import/asset references.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
