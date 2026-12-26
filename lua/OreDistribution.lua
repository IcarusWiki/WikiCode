--- Tables of how often each ore occurs in the game's ore lists.
-- Used through Template:Ore Distribution, which documents the parameters.
local p = {}

local HEADER_STYLE = "background-color:#d3e5ae; color:#231f20;"

local function trimmed(value)
    value = mw.text.trim(value or "")
    return value ~= "" and value or nil
end

local function get_list(lists, name)
    -- error() also puts the page into the category for script errors, so a list that left the game gets noticed
    return lists[name] or error('Ore Distribution: the game has no ore list "' .. name .. '"', 0)
end

local function format_chance(weight, total)
    local percent = weight / total * 100
    if percent < 0.5 then
        return "under 1%"
    end
    return math.floor(percent + 0.5) .. "%"
end

--- Return the rows of one list as pairs of ore and chance.
local function get_rows(list)
    local total = 0
    for _, entry in ipairs(list) do
        total = total + entry[2]
    end
    local rows = {}
    for _, entry in ipairs(list) do
        rows[#rows + 1] = { ore = entry[1], chance = format_chance(entry[2], total) }
    end
    return rows
end

--- columns: one or two of { label = ..., list = name of the game's ore list }
function p.render(columns, title, lists, make_icon)
    local wrapper = mw.html.create("table")
        :addClass("wikitable mw-collapsible")
        :css("text-align", "center")

    if title then
        wrapper:tag("caption"):css({ ["min-width"] = "315px", ["text-align"] = "center" }):wikitext(title)
    end

    if #columns > 1 then
        local labels = wrapper:tag("tr")
        for _, column in ipairs(columns) do
            labels:tag("th"):attr("colspan", 2):cssText(HEADER_STYLE):wikitext(column.label)
        end
    end

    local header = wrapper:tag("tr")
    local row_count = 0
    for _, column in ipairs(columns) do
        header:tag("th"):cssText(HEADER_STYLE):wikitext("Ore")
        header:tag("th"):cssText(HEADER_STYLE):wikitext("% Distribution")
        column.rows = get_rows(get_list(lists, column.list))
        row_count = math.max(row_count, #column.rows)
    end

    for index = 1, row_count do
        local line = wrapper:tag("tr")
        for _, column in ipairs(columns) do
            local row = column.rows[index]
            line:tag("td"):css("text-align", "left"):wikitext(row and make_icon(row.ore) or "")
            line:tag("td"):wikitext(row and row.chance or "")
        end
    end

    return tostring(wrapper)
end

function p.main(frame)
    local args = frame:getParent().args
    local columns = {}
    for _, column in ipairs({
        { label = "Ore", list = trimmed(args[1]) },
        { label = "Surface", list = trimmed(args.surface) },
        { label = "Caves", list = trimmed(args.caves) },
    }) do
        if column.list then
            columns[#columns + 1] = column
        end
    end
    if #columns == 0 then
        error("Ore Distribution: name an ore list", 0)
    end

    local data = mw.loadData("Module:OreDistribution/Data")
    return p.render(columns, trimmed(args.title), data.lists, function(ore)
        return frame:expandTemplate({ title = "Item icon", args = { ore } })
    end)
end

return p
