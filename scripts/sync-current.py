#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
MODULES = {
    "workspace-chrome-quiet": "ziheng-current-chrome",
    "workspace-switcher": "ziheng-current-workspaces",
    "agents-scoped": "ziheng-current-tasks",
    "tabs-neuron": "ziheng-current-tabs",
    "pane-neuron": "ziheng-current-pane",
    "toast-no-codex-finished": "ziheng-current-toast",
    "neuron-status": "ziheng-current-status",
}


def rewrite(text):
    for source, target in MODULES.items():
        text = text.replace(f"mods/{source}/", f"mods/{target}/")
        text = re.sub(r'("(?:mod|toast)"\s*:\s*|mod:\s*)"' + re.escape(source) + '"',
                      lambda match: match[1] + json.dumps(target), text)
    text = text.replace("mods/spaces-compact-a/icons/", "mods/ziheng-current-workspaces/icons/")
    text = text.replace('exec("/usr/bin/python3",', 'exec("python3",')
    text = re.sub(r'exec\("[^"\n]*/herdr-core", (\["read", a\.address, "--lines", "0", "--json"\]), \{ timeout: 2500 \}\)',
                  r'hc(\1)', text)
    text = re.sub(r'const PROJECT_ICONS = new Map\(\[.*?\]\);',
                  'const PROJECT_ICONS = new Map([]);', text, flags=re.S)
    if re.search(r"/Users/|/home/", text):
        raise ValueError("Personal path or machine address found in exported source")
    return text


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def collect(home, layout_name):
    layout = json.loads((home / "layouts" / f"{layout_name}.json").read_text())
    settings = json.loads((home / "settings.json").read_text())
    state_path = home / "layouts" / ".state" / f"{layout_name}.json"
    state = json.loads(state_path.read_text()).get("nodes", {}) if state_path.exists() else {}

    def apply_sizes(node):
        if node.get("id") == "sidebar" and "size" in state.get("sidebar", {}):
            node["size"] = state["sidebar"]["size"]
        for child in node.get("children", []):
            apply_sizes(child)

    apply_sizes(layout)
    layout.pop("floating", None)
    layout.pop("terminal_menu", None)
    for key in ("theme", "font", "font_size", "font_ligatures", "terminal_line_height",
                "terminal_cell_width", "minimum_contrast"):
        if key in settings:
            layout.setdefault(key, settings[key])
    output = {"layouts/ziheng-current.json": rewrite(encode(layout).decode()).encode()}
    for source, target in MODULES.items():
        folder = home / "mods" / source
        if not (folder / "main.js").is_file() or not (folder / "mod.json").is_file():
            raise ValueError(f"Incomplete source module: {source}")
        paths = [folder / "mod.json", *folder.glob("*.js"), *folder.glob("*.svg")]
        if source == "agents-scoped":
            paths.append(folder / "tool-activity.py")
        if source == "neuron-status":
            paths.extend((folder / "media").glob("*.png"))
            paths.extend((folder / "media").glob("*.webp"))
        for path in sorted(paths):
            content = path.read_bytes()
            if path.suffix in (".js", ".json", ".py", ".svg"):
                content = rewrite(content.decode()).encode()
            output[f"mods/{target}/{path.relative_to(folder)}"] = content
    icons = home / "mods" / "spaces-compact-a" / "icons"
    for path in sorted(icons.glob("*.svg")):
        output[f"mods/ziheng-current-workspaces/icons/{path.name}"] = path.read_bytes()
    media = [path for path in output if "/media/" in path]
    if len(media) != 14:
        raise ValueError(f"Expected 14 status images, found {len(media)}")
    output["manifest.json"] = encode({
        "layout": "ziheng-current",
        "source_layout": layout_name,
        "herdr_version": "0.1.18",
        "modules": MODULES,
        "excluded": ["session data", "personal settings", "project icon assignments",
                     "chat extension", "generated editor declarations", "unused orb experiments"],
    })
    return output


def main():
    parser = argparse.ArgumentParser(description="Export the current local Herdr theme without session data.")
    parser.add_argument("--home", type=Path, default=Path(os.environ.get("HERDR_APP_HOME", Path.home() / ".config/herdr-app")))
    parser.add_argument("--source-layout", default="main-workspace-top")
    parser.add_argument("--check", action="store_true", help="Check for drift without writing anything")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.source_layout):
        parser.error("Invalid source layout name")
    try:
        output = collect(args.home.expanduser(), args.source_layout)
        changed = []
        for name, content in output.items():
            target = ROOT / "current" / name
            if target.is_file() and target.read_bytes() == content:
                continue
            changed.append(name)
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        if args.check and changed:
            print("Theme drift:\n" + "\n".join(changed), file=sys.stderr)
            return 1
        print(f"{'Checked' if args.check else 'Exported'} {len(output)} files; {len(changed)} changed.")
        return 0
    except (OSError, ValueError) as error:
        print(f"Sync failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
