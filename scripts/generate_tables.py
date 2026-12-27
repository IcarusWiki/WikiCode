#!/usr/bin/env python3
"""
Generate the Lua data of every table in tables/tables.json.

A table that fails keeps its last file. The others are still written, and the exit code is 1.

Usage:
    python scripts/generate_tables.py --in-dir ../Data/InGameFiles --out-dir .
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

from game_data import GameFiles, to_lua

TABLES_FILE = Path(__file__).resolve().parents[1] / "tables" / "tables.json"


def load_script(path: Path):
    spec = importlib.util.spec_from_file_location(f"table_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lua_module(script: str, table: dict) -> str:
    if not table["rows"]:
        raise ValueError("it has no rows")
    for row in table["rows"]:
        if len(row) != len(table["columns"]):
            raise ValueError(f"row {row[0]} has {len(row)} values but the table has {len(table['columns'])} columns")
    return (
        f"-- Auto-generated from game data by tables/{script}.py\n"
        "-- Do not edit manually. Re-run the script to update.\n"
        f"return {to_lua(table)}\n"
    )


def size(text: str) -> tuple[int, str]:
    """Return the number of rows, or of characters if the file has a layout of its own."""
    rows = re.search(r'^    \["rows"\] = \{\n(.*?)^    \},', text, re.M | re.S)
    return (rows[1].count("\n"), "rows") if rows else (len(text), "characters")


def write_table(entry: dict, scripts: Path, game: GameFiles, out_dir: Path, accept_smaller: bool) -> Path:
    module = load_script(scripts / f"{entry['script']}.py")
    # Most tables return their columns and rows. A table with a layout of its own writes the Lua itself.
    text = module.lua(game) if hasattr(module, "lua") else lua_module(entry["script"], module.build(game))
    file = out_dir / entry["file"]
    if file.is_file() and not accept_smaller:
        old_size, unit = size(file.read_text(encoding="utf-8"))
        new_size = size(text)[0] if unit == size(text)[1] else len(text)
        if new_size * 2 < old_size:
            raise ValueError(
                f"it has less than half its last size ({new_size} instead of {old_size} {unit}). "
                "If the game update really removed that much, run again with --accept-smaller"
            )
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8", newline="\n")
    return file


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the Lua data of the tables in articles.")
    parser.add_argument("--in-dir", type=Path, required=True, help="The InGameFiles folder of IcarusWiki/Data")
    parser.add_argument("--out-dir", type=Path, required=True, help="This repo's folder; the list's file names start there")
    parser.add_argument("--tables", type=Path, default=TABLES_FILE, help="The list of tables. Their scripts are next to it")
    parser.add_argument("--only", metavar="TABLE", help="Generate only this table")
    parser.add_argument("--accept-smaller", metavar="TABLE", help="Accept that this table lost more than half its content")
    args = parser.parse_args(argv)

    tables = json.loads(args.tables.read_text(encoding="utf-8"))
    for name in (args.only, args.accept_smaller):
        if name and name not in tables:
            parser.error(f"there is no table {name}. Tables: {', '.join(tables)}")

    game = GameFiles(args.in_dir)
    failed = False
    for name, entry in tables.items():
        if args.only and name != args.only:
            continue
        try:
            file = write_table(entry, args.tables.parent, game, args.out_dir, name == args.accept_smaller)
        except Exception as exc:  # one broken table must not hold up the others
            reason = str(exc) if isinstance(exc, ValueError) else f"{type(exc).__name__}: {exc}"
            print(f"::error::Table {name} was not updated: {reason}", file=sys.stderr)
            failed = True
        else:
            print(f"Wrote {file}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
