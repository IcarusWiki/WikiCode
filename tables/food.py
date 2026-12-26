"""Every food that gives an effect, with what it restores, its effects and how long it keeps, for the article Food."""

from __future__ import annotations

import re

from game_data import GameFiles, field, is_unreleased, text

WHOLE_CAKE = "Item.Deployable.Food"  # its pieces are the food
LEFT_OUT = {"Item.AnimalFeed", WHOLE_CAKE}
# Where players get items: the game's table and the column that names the items.
SOURCES = {
    "Crafting/D_ProcessorRecipes.json": "Outputs",
    "Items/D_ItemRewards.json": "Rewards",
    "Quests/D_DynamicQuestRewardItems.json": "Rewards",
    "MetaWorkshop/D_WorkshopItems.json": "Item",
    "Traits/D_Decayable.json": "SpoiledItem",
}
STOMACH_SLOT = "BaseFoodStomachSlots_+"
MEALS = ("BaseFoodRecovery_+", "BaseWaterRecovery_+")
STAMINA, HEALTH = "BaseMaximumStamina_+", "BaseMaximumHealth_+"
# The effects that have a column of their own, and the sign after the number.
COLUMNS = {STAMINA: "", "BaseStaminaRegen_+%": "%", HEALTH: "", "BaseHealthRegen_+%": "%", "BaseExperience_+%": "%"}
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


def row_names(value) -> set[str]:
    """Return every item that a value names, in lower case, because the game ignores case in names."""
    if isinstance(value, dict):
        named = {value["RowName"].lower()} if isinstance(value.get("RowName"), str) else set()
        return named.union(*(row_names(part) for key, part in value.items() if key != "Alterations"))
    return set().union(*map(row_names, value)) if isinstance(value, list) else set()


def available_items(game: GameFiles) -> set[str]:
    """Return the items, in lower case, that players can get."""
    given = set().union(*(row_names(field(row, column)) for table, column in SOURCES.items() for row in game.rows(table).values()))
    templates = game.rows("Items/D_ItemTemplate.json")
    given |= {field(row, "ItemStaticData")["RowName"].lower() for name, row in templates.items() if name.lower() in given}
    cakes = {name.lower() for name, item in game.rows("Items/D_ItemsStatic.json").items() if WHOLE_CAKE in tags(item)}
    return given | {f"{cake}_piece" for cake in cakes & given}


def crafted_drinks(game: GameFiles) -> dict[str, dict]:
    """Return the effects, in lower case, that recipes put into a water container, with their rows of D_AlterationModifiers."""
    made = {alteration["RowName"].lower() for recipe in game.rows("Crafting/D_ProcessorRecipes.json").values()
            for output in field(recipe, "Outputs") for alteration in output.get("Alterations", [])}
    rows = [(field(row, "Alteration")["Value"].lower(), field(row, "Modifier")["RowName"].lower(), row)
            for row in game.rows("Alterations/D_AlterationModifiers.json").values()]
    return {modifier: row for alteration, modifier, row in rows if alteration in made and modifier != "none"}


def tags(item: dict) -> set[str]:
    return {tag["TagName"] for tag in field(item, "Manual_Tags")["GameplayTags"]}


def is_live(game: GameFiles, item: dict) -> bool:
    """Tell whether the feature level that an item needs is part of the released game."""
    level = item.get("Metadata", {}).get("RequiredFeatureLevel", {}).get("RowName", "None")
    if level == "None":
        return True
    levels = game.rows("Development/D_FeatureLevels.json")
    if level not in levels:
        raise ValueError(f"{item['Name']} needs the feature level {level}, which isn't in the game's list")
    return level != "DisabledAll" and field(levels[level], "bEnableForShip") and not field(levels[level], "bEnableForPreview")


def plain(value: int | float) -> str:
    return f"{value:.10g}"


def shown_value(statistics: dict[str, dict], name: str, value: int | float) -> int | float:
    """Convert a value to the unit that the game shows."""
    for operation in field(statistics[name], "DisplayOperations"):
        kind, amount = operation["Operation"], operation["Value"]
        if kind == "Division":
            value /= amount
        elif kind == "Multiply":
            value *= amount
        elif kind == "Addition":
            value += amount
        else:
            raise ValueError(f"The statistic {name} uses the unknown operation {kind}")
    return value


def describe(statistics: dict[str, dict], name: str, value: int | float) -> str:
    """Return the game's text for a statistic, such as '+10% Melee Damage'."""
    if name not in statistics:
        raise ValueError(f"The statistic {name} isn't in the game's list")
    value = shown_value(statistics, name, value)
    template = text(field(statistics[name], "PositiveDescription" if value > 0 else "NegativeDescription"))
    description = template.replace("{0}", plain(abs(value)))
    if not description or "{" in description:
        raise ValueError(f"The statistic {name} has no usable text for {value}: {template!r}")
    return description


def food_row(game: GameFiles, item: dict, statistics: dict[str, dict], available: set[str], drinks: dict[str, dict]) -> list | None:
    """Return the table row of an item, or nothing if it isn't a food with an effect."""
    if LEFT_OUT & tags(item) or not is_live(game, item):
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
    drink = drinks.get(modifier_name.lower())
    if item["Name"].lower() not in available and not drink:
        print(f"Food: {name} is left out, as nothing in the game files gives it")
        return None
    if drink:
        # Players make it in a container of their choice, which decides how much water it restores.
        # The item with its own numbers is at most a quest reward.
        restores = {}
        modifier = {"ModifierLifetime": drink.get("ModifierDuration"), "ModifierEffectiveness": drink.get("ModifierEffectiveness", 100)}
    if modifier.get("ModifierEffectiveness", 100) != 100:
        raise ValueError(f"{item['Name']} has the ModifierEffectiveness {modifier['ModifierEffectiveness']}, but the table shows full effects")
    lifetime = number(modifier.get("ModifierLifetime"), f"ModifierLifetime of {item['Name']}")
    if lifetime <= 0:
        raise ValueError(f"{item['Name']} has the ModifierLifetime {lifetime}")
    decay = linked_row(game, item, "Decayable", "Traits/D_Decayable.json")
    spoils = number(field(decay, "SpoilTime"), f"SpoilTime of {decay['Name']}") if decay else 0

    columns = {stat: shown_value(statistics, stat, effects.get(stat, 0)) for stat in COLUMNS}
    return [
        name,
        [describe(statistics, stat, value).removesuffix(RESTORED) for stat, value in restores.items()],
        f"{columns[STAMINA] + columns[HEALTH]:+.10g}",
        f"{plain(lifetime)}s",
        f"{plain(spoils)}s" if spoils else "",
        *(f"{columns[stat]:+.10g}{unit}" for stat, unit in COLUMNS.items()),
        [describe(statistics, stat, value) for stat, value in effects.items() if stat not in COLUMNS and stat != STOMACH_SLOT],
    ]


def build(game: GameFiles) -> dict:
    statistics = game.rows("Stats/D_Stats.json")
    for name in (STOMACH_SLOT, *MEALS, *COLUMNS):
        if name not in statistics:
            raise ValueError(f"The statistic {name} isn't in the game's list. Did the game rename it?")

    if not any("Metadata" in item for item in game.rows("Items/D_ItemsStatic.json").values()):
        raise ValueError("No item has the column Metadata. Did the game rename it?")
    available, drinks = available_items(game), crafted_drinks(game)
    foods: dict[str, list] = {}
    for item in game.rows("Items/D_ItemsStatic.json").values():
        row = food_row(game, item, statistics, available, drinks)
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
