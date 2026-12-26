"""Every food that gives an effect, with what it restores, its effects and how long it keeps, for the article Food."""

from __future__ import annotations

import re

from game_data import GameFiles, field, is_unreleased, text

# Animal feed, items the game hides from its field guide because players can't get them, and whole cakes, whose pieces are the food.
LEFT_OUT = {"Item.AnimalFeed", "FieldGuide.BlackList", "Item.Deployable.Food"}
STOMACH_SLOT = "BaseFoodStomachSlots_+"
MEALS = ("BaseFoodRecovery_+", "BaseWaterRecovery_+")
STAMINA, HEALTH = "BaseMaximumStamina_+", "BaseMaximumHealth_+"
# The effects that have a column of their own, and the sign after the number.
COLUMNS = {STAMINA: "", "BaseStaminaRegen_+%": "%", HEALTH: "", "BaseHealthRegen_+%": "%", "BaseExperience_+%": "%"}
# Values that the game stores in another unit than its text shows.
DIVISORS = {"BaseInternalTemperatureModification_+": 100}
RESTORED = " when Consumed"


def number(value, what: str) -> int | float:
    if type(value) not in (int, float):
        raise ValueError(f"{what} is {value!r}, which isn't a number")
    return value


def read_stats(row: dict, column: str) -> dict[str, int | float]:
    """Return the values of a column such as {'(Value="BaseMaximumHealth_+")': 75}, without the zeros."""
    result = {}
    for key, value in field(row, column).items():
        match = re.fullmatch(r'\(Value="(.+)"\)', key)
        if not match:
            raise ValueError(f"{row['Name']} has the statistic {key} in an unknown format")
        if number(value, f"{match[1]} of {row['Name']}"):
            result[match[1]] = value
    return result


def linked_row(game: GameFiles, item: dict, column: str, table: str) -> dict | None:
    """Return the row of another table that an item names, or nothing if it names none."""
    name = field(item, column)["RowName"]
    if name == "None":
        return None
    rows = game.rows(table)
    if name not in rows:
        raise ValueError(f"{item['Name']} names {name}, which isn't in {table}")
    return rows[name]


def describe(statistics: dict[str, dict], name: str, value: int | float) -> str:
    """Return the game's text for a statistic, such as '+10% Melee Damage'."""
    if name not in statistics:
        raise ValueError(f"The statistic {name} isn't in the game's list")
    template = text(field(statistics[name], "PositiveDescription" if value > 0 else "NegativeDescription"))
    description = template.replace("{0}", f"{abs(value) / DIVISORS.get(name, 1):g}")
    if not description or "{" in description:
        raise ValueError(f"The statistic {name} has no usable text for {value}: {template!r}")
    return description


def food_row(game: GameFiles, item: dict, statistics: dict[str, dict]) -> list | None:
    """Return the table row of an item, or nothing if it isn't a food with an effect."""
    if LEFT_OUT & {tag["TagName"] for tag in field(item, "Manual_Tags")["GameplayTags"]}:
        return None
    consumable = linked_row(game, item, "Consumable", "Traits/D_Consumable.json")
    modifier = consumable and field(consumable, "Modifier")
    modifier_name = modifier and modifier.get("Modifier", {}).get("RowName", "None")
    if not modifier_name or modifier_name == "None":
        return None
    states = game.rows("Modifiers/D_ModifierStates.json")
    if modifier_name not in states:
        raise ValueError(f"{item['Name']} gives the effect {modifier_name}, which isn't in Modifiers/D_ModifierStates.json")
    restores, effects = read_stats(consumable, "Stats"), read_stats(states[modifier_name], "GrantedStats")
    if not effects or not (STOMACH_SLOT in effects or any(name in restores for name in MEALS)):
        return None

    itemable = linked_row(game, item, "Itemable", "Traits/D_Itemable.json")
    game_name = field(itemable, "DisplayName") if itemable else ""
    if is_unreleased(game_name):
        return None
    name = text(game_name)
    if not name:
        raise ValueError(f"{item['Name']} has no name")
    if modifier.get("ModifierEffectiveness", 100) != 100:
        raise ValueError(f"{item['Name']} has the ModifierEffectiveness {modifier['ModifierEffectiveness']}, but the table shows full effects")
    lifetime = number(modifier.get("ModifierLifetime"), f"ModifierLifetime of {item['Name']}")
    if lifetime <= 0:
        raise ValueError(f"{item['Name']} has the ModifierLifetime {lifetime}")
    decay = linked_row(game, item, "Decayable", "Traits/D_Decayable.json")
    spoils = number(field(decay, "SpoilTime"), f"SpoilTime of {decay['Name']}") if decay else 0

    return [
        name,
        [describe(statistics, stat, value).removesuffix(RESTORED) for stat, value in restores.items()],
        f"{effects.get(STAMINA, 0) + effects.get(HEALTH, 0):+g}",
        f"{lifetime:g}s",
        f"{spoils:g}s" if spoils else "",
        *(f"{effects.get(stat, 0):+g}{unit}" for stat, unit in COLUMNS.items()),
        [describe(statistics, stat, value) for stat, value in effects.items() if stat not in COLUMNS and stat != STOMACH_SLOT],
    ]


def build(game: GameFiles) -> dict:
    statistics = game.rows("Stats/D_Stats.json")
    for name in (STOMACH_SLOT, *MEALS, *COLUMNS):
        if name not in statistics:
            raise ValueError(f"The statistic {name} isn't in the game's list. Did the game rename it?")

    foods: dict[str, list] = {}
    for item in game.rows("Items/D_ItemsStatic.json").values():
        row = food_row(game, item, statistics)
        if not row:
            continue
        if row[0] in foods:
            raise ValueError(f"Two foods are called {row[0]}")
        foods[row[0]] = row
    numbers = ["COMBINED +MAX", "BUFF DURATION", "SPOIL TIME", "MAX STAMINA", "STAMINA REGEN %", "MAX HEALTH", "HEALTH REGEN %", "EXP GAIN %"]
    return {
        "class": "sticky-col-table",
        "align": "center",
        "columns": [
            {"label": "FOOD ITEM", "type": "item"},
            {"label": "RESTORES", "type": "lines", "sort": "number"},
            *({"label": label, "type": "text", "sort": "number"} for label in numbers),
            {"label": "MISCELLANEOUS", "type": "lines"},
        ],
        "rows": [foods[name] for name in sorted(foods, key=lambda name: (name.lower(), name))],
    }
