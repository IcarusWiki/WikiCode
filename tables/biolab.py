"""The legendary weapons of the Bio-Lab with their upgrades, for Module:BioLab.

A weapon's stats name the effects that change them: flat is added, percent multiplies, divide shortens a time. biolab.js calculates them.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from game_data import GameFiles, asset, field, text, to_lua

# Corrected connector points, by weapon. The wiki shows flat pictures, and the game's points fit its turning 3D models.
PICTURES_FILE = Path(__file__).with_name("biolab_pictures.json")

# Label in the game's stats panel, game table, column, kind, and the effects that change the stat
STATS = [
    ("Health", "Durable", "Max_Durability", "number", {}),
    ("Melee Damage", "ToolDamage", "Melee_Damage", "number", {"flat": "BaseMeleeDamage_+", "percent": "BaseMeleeDamage_+%"}),
    ("Felling Damage", "ToolDamage", "Felling_Damage", "number", {"flat": "BaseFellingDamage_+", "percent": "BaseFellingDamage_+%"}),
    ("Fire Damage", None, "", "number", {"flat": "BaseFireDamage_+", "percent": "BaseFireDamage_+%"}),
    ("Frost Damage", None, "", "number", {"flat": "BaseFrostDamage_+", "percent": "BaseFrostDamage_+%"}),
    ("Poison Damage", None, "", "number", {"flat": "BasePoisonDamage_+", "percent": "BasePoisonDamage_+%"}),
    ("Ammo Capacity", "FirearmData", "AmmoCapacity", "number", {"flat": "BaseAmmoCapacity_+"}),
    ("Rate of Fire", "FirearmData", "RoundsPerMinute", "per minute", {"percent": "BaseRateOfFirePerMinute_+%"}),
    ("Reload Speed", "FirearmData", "ReloadTime", "seconds", {"divide": "BaseReloadSpeed_+%"}),
    ("Item Weight", "Itemable", "Weight", "weight", {"flat": "BaseWeight_+"}),
    ("Launch Force", "FirearmData", "LaunchForce", "number", {}),
]
TRAIT_FILES = {
    "Itemable": "Traits/D_Itemable.json",
    "Durable": "Traits/D_Durable.json",
    "ToolDamage": "Tools/D_ToolDamage.json",
    "FirearmData": "Tools/D_FirearmData.json",
}
# A firearm's own damage bonus comes from another field, but is shown as this effect, so the planner adds an upgrade's to it.
# The game's panel shows neither, so nobody has seen yet whether the game adds or multiplies them
WEAPON_DAMAGE = "BaseProjectileDamage_+%"
# The game shows no more than this: a Javelin Launcher (50%) with Piercing Attachment (100%) has 100% (seen on 2026-12-27). Not in its files
MAXIMA = {"BaseHardenedPointPenetration_%": 100}
OPERATIONS = {"Division": lambda value: 1 / value, "Multiply": lambda value: value}


def read_pictures() -> dict:
    return json.loads(PICTURES_FILE.read_text(encoding="utf-8"))


def row_name(row: dict, name: str) -> str:
    return row.get(name, {}).get("RowName", "None")


def number(row: dict, name: str, owner: str) -> float:
    value = field(row, name)
    # biolab.js refuses bigger numbers
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or abs(value) > 1e9:
        raise ValueError(f"{owner} has no usable number in {name}: {value!r}")
    return value


def picture(value: str, owner: str) -> str:
    name = asset(value)
    # The name goes into a file link, so nothing else than a plain name may pass
    if not re.fullmatch(r"\w+", name, re.ASCII):
        raise ValueError(f"{owner} has no usable picture: {value}")
    return name


def label(row: dict, owner: str) -> str:
    name = text(row.get("DisplayName", "")).strip()
    if not name:
        raise ValueError(f"{owner} has no name")
    return name


class BioLab:
    def __init__(self, game: GameFiles, pictures: dict) -> None:
        self.pictures = pictures
        self.shop = game.rows("LivingItems/D_LivingItemShopItems.json")
        self.templates = game.rows("Items/D_ItemTemplate.json")
        self.statics = game.rows("Items/D_ItemsStatic.json")
        self.slots = game.rows("Traits/D_LivingItem.json")
        self.upgrades = game.rows("LivingItems/D_LivingItemUpgrades.json")
        self.alterations = game.rows("Alterations/D_Alterations.json")
        self.stats = game.rows("Stats/D_Stats.json")
        self.currency_rows = game.rows("Currency/D_MetaCurrency.json")
        self.conversions = game.rows("Currency/D_CurrencyConversions.json")
        self.traits = {trait: game.rows(path) for trait, path in TRAIT_FILES.items()}
        self.currencies: dict[str, dict] = {}
        self.effects: dict[str, dict] = {}

    def currency(self, name: str) -> str:
        if name not in self.currency_rows:
            raise ValueError(f"Unknown currency {name}")
        row = self.currency_rows[name]
        color = row.get("Color", {})
        red, green, blue = (color.get(part, 0) for part in "RGB")
        if not all(type(part) is int and 0 <= part <= 255 for part in (red, green, blue)):
            raise ValueError(f"Currency {name} has no usable color: {color}")
        self.currencies[name] = {
            "name": label(row, f"Currency {name}"),
            "icon": picture(row.get("Icon", ""), f"Currency {name}"),
            "color": f"#{red:02x}{green:02x}{blue:02x}",
        }
        return name

    def cost(self, entries: list[dict], owner: str) -> list[list]:
        if not entries:
            raise ValueError(f"{owner} has no cost")
        return [[self.currency(row_name(entry, "Meta")), number(entry, "Amount", owner)] for entry in entries]

    def effect_text(self, name: str) -> dict | None:
        """Return an effect's wording, or None for the game's internal settings, which have no text."""
        if name not in self.stats:
            raise ValueError(f"Unknown effect {name}")
        row = self.stats[name]
        plus, minus = (text(row.get(column, "")).strip() for column in ("PositiveDescription", "NegativeDescription"))
        if not plus:
            return None
        factor = 1
        for step in row.get("DisplayOperations", []):
            if step["Operation"] not in OPERATIONS:
                raise ValueError(f"Effect {name} is shown with the unknown operation {step['Operation']}")
            value = number(step, "Value", f"Effect {name}")
            if not value:
                raise ValueError(f"Effect {name} is shown multiplied or divided by 0")
            factor *= OPERATIONS[step["Operation"]](value)
        return {"plus": plus, "minus": minus, **({"factor": factor} if factor != 1 else {}), **({"max": MAXIMA[name]} if name in MAXIMA else {})}

    def read_effects(self, values: dict[str, float]) -> list[list]:
        effects = []
        for key, amount in values.items():
            # Looks like (Value="BaseMeleeDamage_+")
            match = re.fullmatch(r'\(Value="([^"]+)"\)', key)
            name = match[1] if match else key
            wording = self.effect_text(name)
            if wording and number(values, key, f"Effect {name}"):
                self.effects[name] = wording
                effects.append([name, amount])
        return effects

    def upgrade(self, name: str) -> dict:
        row = self.upgrades.get(name)
        alteration = self.alterations.get(row_name(row, "AlterationToApply")) if row else None
        if not alteration:
            raise ValueError(f"Upgrade {name} is missing in the game files")
        owner = f"Upgrade {name}"
        return {
            "name": label(alteration, owner),
            "description": text(alteration.get("Description", "")).strip(),
            "icon": picture(alteration.get("Icon", ""), owner),
            "cost": self.cost(row.get("UpgradeCost", []), owner),
            "effects": self.read_effects(alteration.get("Stats", {})),
        }

    def weapon_slots(self, weapon: str, living_item: str) -> list[dict]:
        rows = self.slots.get(living_item, {}).get("UpgradeSlots")
        if not rows:
            raise ValueError(f"{weapon} has no upgrade slots")
        pins = self.pictures.get(weapon, {}).get("pins", [None] * len(rows))
        if len(pins) != len(rows):
            raise ValueError(f"{PICTURES_FILE.name} has {len(pins)} points for {weapon}, which has {len(rows)} slots")
        slots = []
        for row, corrected in zip(rows, pins):
            at, bend, pin = ([number({"X": 0, "Y": 0, **row.get(name, {})}, axis, f"A slot of {weapon}") for axis in "XY"] for name in ("SlotPosition2D", "PinBendPosition2D", "PinPosition2D"))
            if [at[0], pin[1]] == bend:
                sideways_first = False
            elif [pin[0], at[1]] == bend:
                sideways_first = True
            else:
                raise ValueError(f"The connector of a slot of {weapon} isn't made of a horizontal and a vertical line")
            if corrected is not None:
                if len(corrected) != 2:
                    raise ValueError(f"{PICTURES_FILE.name} has a point for {weapon} that isn't [x, y]")
                pin = [number(dict(zip("XY", corrected)), axis, f"A point for {weapon}") for axis in "XY"]
            bend = [pin[0], at[1]] if sideways_first else [at[0], pin[1]]
            if not row.get("AvailableUpgrades"):
                raise ValueError(f"A slot of {weapon} has no upgrades")
            slots.append({"at": at, "bend": bend, "pin": pin, "upgrades": [self.upgrade(entry["RowName"]) for entry in row["AvailableUpgrades"]]})
        return slots

    def weapon(self, name: str, row: dict) -> dict:
        static = self.statics.get(row_name(self.templates.get(row_name(row, "ItemTemplate"), {}), "ItemStaticData"), {})
        traits = {}
        for trait, rows in self.traits.items():
            wanted = row_name(static, trait)
            if wanted != "None" and wanted not in rows:
                raise ValueError(f"{name} names the row {wanted}, which {TRAIT_FILES[trait]} doesn't have")
            traits[trait] = rows.get(wanted, {})
        itemable, firearm = traits["Itemable"], traits["FirearmData"]
        stats = []
        for title, trait, column, kind, changes in STATS:
            if trait and not traits[trait]:
                continue
            base = round(number(traits[trait], column, name), 3) if trait else 0
            stats.append({"label": title, "kind": kind, "base": base, **changes})
        effects = self.read_effects(static.get("AdditionalStats", {}))
        bonus = round((number({"DamageMultiplier": 1, **firearm}, "DamageMultiplier", name) - 1) * 100)
        if bonus:
            self.effects[WEAPON_DAMAGE] = self.effect_text(WEAPON_DAMAGE)
            bonus += sum(amount for effect, amount in effects if effect == WEAPON_DAMAGE)
            effects = [[WEAPON_DAMAGE, bonus]] + [entry for entry in effects if entry[0] != WEAPON_DAMAGE]
        return {
            "id": name,
            "name": label(itemable, name),
            "description": text(itemable.get("Description", "")).strip(),
            "flavor": text(itemable.get("FlavorText", "")).strip(),
            "picture": picture(row.get("ItemImage", ""), name),
            "background": picture(row.get("ItemBackground", ""), name),
            "shop_background": picture(row.get("ShopBackground", ""), name),
            "cost": self.cost(row.get("Cost", []), name),
            "stats": stats,
            "effects": effects,
            "slots": self.weapon_slots(name, row_name(static, "LivingItem")),
        }

    def licence(self) -> dict:
        for row in self.conversions.values():
            if row_name(row, "ConvertedCurrency") == "Licence":
                return {
                    "amount": number(row, "StartingAmount", "The licence"), "currency": self.currency(row_name(row, "StartingCurrency")),
                    "received": number(row, "ConvertedAmount", "The licence"), "received_currency": self.currency("Licence"),
                }
        raise ValueError("The game files have no price for a licence")

    def store_rows(self) -> list[list[int]]:
        """Return the store's rows as in the game: weapons of the DLC first, then the others by the expansion that added them."""
        dlc: list[int] = []
        others: dict[str, list[int]] = {}
        for index, row in enumerate(self.shop.values(), start=1):
            if row_name(row, "RequiredPackageToPurchase") != "None":
                dlc.append(index)
            else:
                others.setdefault(row_name(row.get("Metadata", {}), "RequiredFeatureLevel"), []).append(index)
        return [row for row in (dlc, *others.values()) if row]

    def build(self) -> dict:
        if not self.shop:
            raise ValueError("The game's store sells no weapons")
        weapons = [self.weapon(name, row) for name, row in self.shop.items()]
        licence = self.licence()
        return {"currencies": self.currencies, "effects": self.effects, "licence": licence, "store": self.store_rows(), "weapons": weapons}


def build(game: GameFiles, pictures: dict) -> dict:
    return BioLab(game, pictures).build()


def lua(game: GameFiles) -> str:
    return (
        "-- Auto-generated from game data by tables/biolab.py\n"
        "-- Do not edit manually. Re-run the script to update.\n"
        f"return {to_lua(build(game, read_pictures()))}\n"
    )
