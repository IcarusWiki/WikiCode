"""The storms of the weather forecast, for the article Weather Events."""

from __future__ import annotations

from game_data import GameFiles, asset, field, text

# The storms that the forecast can pick. The game's other two normal pools hold the same storms with other chances.
POOL = "All_Weather"

# Biome article on the wiki: the game's biome groups. The table lists biomes in this order.
BIOMES = {
    "Forest": ["Olympus_Conifer", "Olympus_Riverlands", "Styx_Forest"],
    "Grasslands": ["Pro_Conifer"],
    "Arctic": ["Olympus_Arctic", "Olympus_SouthernGlacier", "Styx_Arctic", "Pro_Arctic", "Ely_Northern_Arctic", "Ely_Southern_Arctic"],
    "Ice Sheet": ["Pro_IceSheet"],
    "Desert": ["Olympus_Desert", "Olympus_DesertCanyons", "Styx_Desert", "Ely_Desert"],
    "Tundra": ["Pro_Tundra", "Ely_Tundra"],
    "Swamp": ["Pro_Swamp", "Ely_Swamp"],
    "Volcanic": ["Pro_Volcanic", "Ely_Northern_Volcanic", "Ely_Southern_Volcanic"],
    "Ashlands": ["Pro_Ashlands"],
    "Geothermal": ["Ely_Geothermal"],
}
BIOME_OF_GROUP = {group: biome for biome, groups in BIOMES.items() for group in groups}

# Start of a biome group's name: the map
MAPS = {"Olympus": "Olympus", "Styx": "Styx", "Pro": "Prometheus", "Ely": "Elysium"}

COLUMNS = [
    {"label": "Storm", "type": "text"},
    {"label": "Biome", "type": "list"},
    {"label": "Map", "type": "list"},
    {"label": "Length in Seconds", "type": "number"},
    {"label": "Tier", "type": "number"},
    {"label": "", "type": "file"},
]


def released_groups(game: GameFiles) -> set[str]:
    """Return the biome groups with at least one region that has a name and isn't marked as unreleased."""
    regions = game.rows("Prospects/D_Biomes.json")
    return {
        name for name, group in game.rows("Weather/D_WeatherBiomeGroups.json").items()
        if any(text(regions.get(region["RowName"], {}).get("DisplayName", "")) for region in field(group, "AvaliableBiomes"))
    }


def build(game: GameFiles) -> dict:
    events = game.rows("Weather/D_WeatherEvents.json")
    tiers = game.rows("Weather/D_WeatherTierIcon.json")
    pools = game.rows("Weather/D_WeatherPools.json")
    released = released_groups(game)
    if POOL not in pools:
        raise ValueError(f"The game has no weather pool {POOL}")

    storms: dict[tuple, dict[str, set]] = {}
    pictures: dict[str, dict[str, set]] = {biome: {} for biome in BIOMES}
    for entry in field(pools[POOL], "WeatherEvents"):
        event_id = entry["Event"]["RowName"]
        if event_id not in events:
            raise ValueError(f"The weather pool names {event_id}, which doesn't exist")
        event = events[event_id]
        name, tier = text(field(event, "WeatherName")), field(event, "Tier")
        groups = [group["RowName"] for group in field(event, "BiomeGroups")]
        if unknown := sorted(group for group in groups if group in released and group not in BIOME_OF_GROUP):
            raise ValueError(f"Unknown biome group {', '.join(unknown)} of storm {name or event_id}. Add it to BIOMES in tables/weather.py")
        groups = [group for group in groups if group in BIOME_OF_GROUP]
        if not groups:
            continue  # never picked anywhere on the wiki's maps
        picture = asset(field(event, "WeatherImage"))
        if not name or not picture:
            raise ValueError(f"Storm {event_id} has no {'picture' if name else 'name'}")

        storm = storms.setdefault((tier, name, field(event, "DurationSeconds")), {"biomes": set(), "maps": set()})
        for group in groups:
            biome = BIOME_OF_GROUP[group]
            storm["biomes"].add(biome)
            storm["maps"].add(MAPS[group.split("_")[0]])
            pictures[biome].setdefault(f"{picture}.png", set()).add((tier, name))

    rows = [
        [name, [biome for biome in BIOMES if biome in storm["biomes"]], [map_name for map_name in MAPS.values() if map_name in storm["maps"]],
         length, tier, f"{asset(field(tiers[f'Tier{tier}'], 'TierIcon'))}.png"]
        for (tier, name, length), storm in sorted(storms.items())
    ]
    return {
        "columns": COLUMNS,
        "rows": rows,
        # Biome: its pictures, each with the storms that use it; the picture of the lightest storm comes first
        "pictures": {
            biome: [[file, list(dict.fromkeys(name for _, name in sorted(users)))]
                    for file, users in sorted(files.items(), key=lambda item: (min(item[1]), item[0]))]
            for biome, files in pictures.items() if files
        },
    }
