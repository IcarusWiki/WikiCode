"""Helpers for tables/*.py: read the game's data tables and write Lua."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from generate_tree_data import lua_string, parse_nsloctext


class GameFiles:
    """The InGameFiles folder of IcarusWiki/Data."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def rows(self, path: str) -> dict[str, dict]:
        """Return a table's rows by name, in the game's order. The files leave out values that equal the table's defaults."""
        try:
            table = json.loads((self.root / path).read_text(encoding="utf-8-sig"))
        except FileNotFoundError:
            raise ValueError(f"The game file {path} is missing") from None
        except json.JSONDecodeError as exc:
            raise ValueError(f"The game file {path} is broken: {exc}") from None
        defaults = table.get("Defaults", {})
        return {row["Name"]: {**defaults, **row} for row in table["Rows"]}


def field(row: dict, name: str):
    """Return a value that every row should have. Notices if the game renamed a column."""
    if name not in row:
        raise ValueError(f"{row.get('Name')} has no column {name}. Did the game rename it?")
    return row[name]


def is_unreleased(value: str) -> bool:
    """Tell whether a text is marked [DNT] (do not translate), as the game does for unreleased content."""
    return parse_nsloctext(value).upper().startswith("[DNT]")


def text(value: str) -> str:
    """Return the English text. Unreleased content gives an empty text."""
    result = parse_nsloctext(value)
    if result and result == value:
        raise ValueError(f"Unknown text format: {value}")
    return "" if is_unreleased(value) else result


def asset(value: str) -> str:
    """Return the name of a picture or other asset, such as Winds_Light for Texture2D'/Game/UI/Winds_Light.Winds_Light'."""
    match = re.search(r"\.([^./']+)'?$", value or "")
    return match[1] if match else ""


def _is_container(value) -> bool:
    return isinstance(value, (dict, list, tuple))


def to_lua(value, indent: int = 0) -> str:
    """Return a value as Lua. Lists of lists and tables that hold lists get one line per entry."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        if not math.isfinite(value):
            raise ValueError(f"Cannot write the number {value} as Lua")
        return f"{value:g}" if isinstance(value, float) else str(value)
    if isinstance(value, str):
        return lua_string(value)
    if not _is_container(value):
        raise TypeError(f"Cannot write {value!r} as Lua")
    if not value:
        return "{}"
    if isinstance(value, dict):
        entries = [f"[{lua_string(key)}] = {to_lua(entry, indent + 1)}" for key, entry in value.items()]
        split = any(_is_container(entry) for entry in value.values())
    else:
        entries = [to_lua(entry, indent + 1) for entry in value]
        split = all(_is_container(entry) for entry in value)
    if not split:
        return f"{{ {', '.join(entries)} }}"
    pad = "    " * indent
    return "{\n" + "".join(f"{pad}    {entry},\n" for entry in entries) + pad + "}"
