--- Viewer and build planner for the legendary weapons of the Bio-Lab.
-- {{#invoke:BioLab|render}} shows the store with all weapons, {{#invoke:BioLab|render|weapon=Biotech Maul}} shows one weapon.
-- The page is complete without JavaScript. MediaWiki:Gadgets/bioLab/main.js turns it into the planner.
local data = mw.loadData("Module:BioLab/Data")

local p = {}

-- The part of the game's screen that the stage shows, in the game's units from the middle of the screen
local STAGE = { left = -1450, top = -930, width = 2500, height = 1680 }
-- The weapon picture on it
local PICTURE = { x = -130, y = -20, size = 1580 }
-- Slots to the right of this open their upgrades to the left
local OPEN_LEFT_FROM = 300

local function plain(text)
    return mw.text.nowiki(text)
end

--- JSON for an attribute. MediaWiki would run a "{{" in a game text as a template, also inside an attribute.
local function json(value)
    return (mw.text.jsonEncode(value):gsub("{{", "\\u007b\\u007b"))
end

local function image(name, size, alt)
    return ("[[File:%s.png|%s|link=|alt=%s]]"):format(name, size, plain(alt or ""))
end

local function percent(value, whole)
    return ("%.2f%%"):format(value / whole * 100)
end

local function format_number(value, decimals)
    local scale = 10 ^ decimals
    local rounded = math.floor(tonumber(("%.12g"):format(math.abs(value) * scale)) + 0.5) / scale
    local text = mw.getLanguage("en"):formatNum(rounded)
    return (value < 0 and rounded ~= 0) and "-" .. text or text
end

local STAT_FORMATS = {
    ["number"] = function(value) return format_number(value, 0) end,
    ["per minute"] = function(value) return format_number(value, 0) .. " per minute" end,
    ["seconds"] = function(value) return format_number(value, 2) .. " seconds" end,
    ["weight"] = function(value) return format_number(value / 1000, 2) .. " kg" end,
}

-- The game's note where an effect has no negative wording
local NO_WORDING = "This should not be a negative value."

--- The game's wording for an effect. The same as effectText in bioLab.js.
local function effect_text(name, amount)
    local effect = data.effects[name]
    local value = amount * (effect.factor or 1)
    local wording, number = effect.plus, format_number(math.abs(value), 2)
    if value < 0 then
        if effect.minus:find("{0}", 1, true) and effect.minus ~= effect.plus then
            wording = effect.minus
        elseif effect.plus:find("{0}", 1, true) then
            wording = wording:gsub("%+{0}", "{0}", 1)
            number = "-" .. number
        elseif effect.minus ~= "" and effect.minus ~= NO_WORDING then
            wording = effect.minus
        end
    end
    return (wording:gsub("{0}", number))
end

local function add_costs(parent, costs)
    for _, cost in ipairs(costs) do
        local currency = data.currencies[cost[1]]
        local chip = parent:tag("span")
            :addClass("iww-biolab-cost")
            :attr("data-iww-biolab-currency", cost[1])
            :css("color", currency.color)
        chip:wikitext(image(currency.icon, "20x20px"))
        chip:tag("span"):addClass("iww-biolab-amount"):wikitext(format_number(cost[2], 0))
        chip:tag("span"):addClass("iww-biolab-currency"):wikitext(plain(currency.name))
    end
end

local function add_effects(parent, effects)
    for _, effect in ipairs(effects) do
        parent:tag("div"):addClass("iww-biolab-effect"):wikitext(plain(effect_text(effect[1], effect[2])))
    end
end

local function add_about(parent, weapon)
    local about = parent:tag("div"):addClass("iww-biolab-about")
    about:tag("div"):addClass("iww-biolab-title"):attr({ role = "heading", ["aria-level"] = "3" }):wikitext(plain(weapon.name))
    about:tag("div"):addClass("iww-biolab-description"):wikitext(plain(weapon.description))
    if weapon.flavor ~= "" then
        about:tag("div"):addClass("iww-biolab-flavor"):wikitext(plain(weapon.flavor))
    end
end

--- A straight line from one point to another
local function add_line(parent, from, to)
    local x, y = math.min(from[1], to[1]), math.min(from[2], to[2])
    local width, height = math.abs(from[1] - to[1]), math.abs(from[2] - to[2])
    parent:tag("div")
        :addClass("iww-biolab-line")
        :addClass(width >= height and "is-horizontal" or "is-vertical")
        :css({
            left = percent(x - STAGE.left, STAGE.width),
            top = percent(y - STAGE.top, STAGE.height),
            width = percent(width, STAGE.width),
            height = percent(height, STAGE.height),
        })
end

local function add_slot(stage, slot)
    local wrapper = stage:tag("div"):addClass("iww-biolab-slot")
    add_line(wrapper, slot.at, slot.bend)
    add_line(wrapper, slot.bend, slot.pin)

    local function place(element, point)
        return element:css({ left = percent(point[1] - STAGE.left, STAGE.width), top = percent(point[2] - STAGE.top, STAGE.height) })
    end
    place(wrapper:tag("div"):addClass("iww-biolab-pin"), slot.pin)
    place(wrapper:tag("div"):addClass("iww-biolab-slot-button"), slot.at)

    local upgrades = place(wrapper:tag("div"):addClass("iww-biolab-upgrades"), slot.at)
    if slot.at[1] > OPEN_LEFT_FROM then
        upgrades:addClass("is-left")
    end
    for _, upgrade in ipairs(slot.upgrades) do
        local option = upgrades:tag("div"):addClass("iww-biolab-upgrade")
        option:tag("div"):addClass("iww-biolab-icon"):wikitext(image(upgrade.icon, "96x96px"))
        local details = option:tag("div"):addClass("iww-biolab-details")
        details:tag("div"):addClass("iww-biolab-upgrade-name"):wikitext(plain(upgrade.name))
        if upgrade.description ~= "" then
            details:tag("div"):addClass("iww-biolab-description"):wikitext(plain(upgrade.description))
        end
        add_costs(details:tag("div"):addClass("iww-biolab-costs"), upgrade.cost)
        add_effects(details:tag("div"):addClass("iww-biolab-effects"), upgrade.effects)
    end
end

local function copy_pairs(entries)
    local result = {}
    for index, entry in ipairs(entries) do
        result[index] = { entry[1], entry[2] }
    end
    return result
end

--- What the script needs for its calculation. Tables from mw.loadData can't be encoded as they are.
local function weapon_json(weapon)
    local result = { stats = {}, effects = copy_pairs(weapon.effects), slots = {} }
    for index, stat in ipairs(weapon.stats) do
        result.stats[index] = {
            label = stat.label, kind = stat.kind, base = stat.base, flat = stat.flat, percent = stat.percent, divide = stat.divide,
        }
    end
    for index, slot in ipairs(weapon.slots) do
        result.slots[index] = {}
        for number, upgrade in ipairs(slot.upgrades) do
            result.slots[index][number] = { cost = copy_pairs(upgrade.cost), effects = copy_pairs(upgrade.effects) }
        end
    end
    return json(result)
end

--- The effects that the shown weapons use, with their wording
local function effects_json(weapons)
    local effects = {}
    local function add(entries)
        for _, entry in ipairs(entries) do
            local effect = data.effects[entry[1]]
            effects[entry[1]] = { plus = effect.plus, minus = effect.minus, factor = effect.factor, max = effect.max }
        end
    end
    for _, weapon in ipairs(weapons) do
        add(weapon.effects)
        for _, slot in ipairs(weapon.slots) do
            for _, upgrade in ipairs(slot.upgrades) do
                add(upgrade.effects)
            end
        end
    end
    return json({ effects = effects })
end

local function add_weapon(parent, weapon)
    local wrapper = parent:tag("div"):addClass("iww-biolab-weapon"):attr("data-iww-biolab-weapon", weapon_json(weapon))
    add_about(wrapper, weapon)

    local main = wrapper:tag("div"):addClass("iww-biolab-main")
    local stage = main:tag("div"):addClass("iww-biolab-stage")
    stage:tag("div"):addClass("iww-biolab-background"):wikitext(image(weapon.background, "1000px"))
    stage:tag("div")
        :addClass("iww-biolab-picture")
        :css({
            left = percent(PICTURE.x - PICTURE.size / 2 - STAGE.left, STAGE.width),
            top = percent(PICTURE.y - PICTURE.size / 2 - STAGE.top, STAGE.height),
            width = percent(PICTURE.size, STAGE.width),
            height = percent(PICTURE.size, STAGE.height),
        })
        :wikitext(image(weapon.picture, "800px", weapon.name))
    for _, slot in ipairs(weapon.slots) do
        add_slot(stage, slot)
    end

    local panel = main:tag("div"):addClass("iww-biolab-panel")
    panel:tag("div"):addClass("iww-biolab-heading"):wikitext("Item Stats")
    local rows = panel:tag("div"):addClass("iww-biolab-stats"):tag("div"):addClass("iww-biolab-rows")
    for _, stat in ipairs(weapon.stats) do
        if stat.base ~= 0 then
            local row = rows:tag("div"):addClass("iww-biolab-row")
            row:tag("span"):addClass("iww-biolab-row-label"):wikitext(plain(stat.label))
            row:tag("span"):addClass("iww-biolab-row-value"):wikitext(STAT_FORMATS[stat.kind](stat.base))
        end
    end
    add_effects(rows, weapon.effects)
    panel:tag("div"):addClass("iww-biolab-total")
    wrapper:tag("div"):addClass("iww-biolab-back"):wikitext("Return to Store")
end

local function add_store(parent)
    local store = parent:tag("div"):addClass("iww-biolab-store")
    for _, row in ipairs(data.store) do
        local line = store:tag("div"):addClass("iww-biolab-store-row")
        for _, index in ipairs(row) do
            local weapon = data.weapons[index]
            local card = line:tag("div"):addClass("iww-biolab-card"):attr("data-iww-biolab-card", index)
            card:tag("div"):addClass("iww-biolab-background"):wikitext(image(weapon.shop_background, "300px"))
            card:tag("div"):addClass("iww-biolab-card-picture"):wikitext(image(weapon.picture, "300px"))
            card:tag("div"):addClass("iww-biolab-card-name"):wikitext(plain(weapon.name))
            add_costs(card:tag("div"):addClass("iww-biolab-card-cost"), weapon.cost)
        end
    end
    local licence = store:tag("div"):addClass("iww-biolab-licence")
    add_costs(licence, { { data.licence.currency, data.licence.amount } })
    licence:tag("span"):wikitext("→")
    add_costs(licence, { { data.licence.received_currency, data.licence.received } })
end

local function find_weapon(name)
    for _, weapon in ipairs(data.weapons) do
        if weapon.name:lower() == name:lower() then
            return weapon
        end
    end
    -- error() also puts the page into the category for script errors, so a weapon that left the game gets noticed
    error("BioLab: the game's Bio-Lab has no such weapon", 0)
end

function p.render(frame)
    local name = mw.text.trim(frame.args.weapon or "")
    local weapons = name ~= "" and { find_weapon(name) } or data.weapons
    local wrapper = mw.html.create("div"):addClass("iww-biolab"):attr("data-iww-biolab", effects_json(weapons))
    if name == "" then
        add_store(wrapper)
    end
    for _, weapon in ipairs(weapons) do
        add_weapon(wrapper, weapon)
    end
    return frame:extensionTag("templatestyles", "", { src = "Module:BioLab/styles.css" })
        .. tostring(wrapper)
        .. "[[Category:Pages using Bio-Lab]]"
end

return p
