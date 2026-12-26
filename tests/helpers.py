"""Shared by the tests. They need IcarusWiki/Data cloned next to this repo."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GAME_DATA = REPO.parent / "Data" / "InGameFiles"


def generate(in_dir, out_dir):
    return subprocess.run(
        [sys.executable, str(REPO / "scripts" / "generate_tree_data.py"),
         "--in-dir", str(in_dir), "--out-dir", str(out_dir)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def rows(folder, name):
    data = json.loads((GAME_DATA / folder / name).read_text(encoding="utf-8"))
    return data["Rows"]


def block(lua, name):
    """Return the text of one top-level entry of a generated table."""
    match = re.search(r'^    \["' + re.escape(name) + r'"\] = \{\n(.*?)^    \},', lua, re.M | re.S)
    assert match, f"{name} is not in the output"
    return match.group(1)


def nodes(lua):
    section = lua.split("data.nodes = {")[1].split("data.connections = {")[0]
    names = re.findall(r'^    \["([^"]+)"\] = \{', section, re.M)
    return {name: block(section, name) for name in names}
