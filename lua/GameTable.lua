--- Tables and pictures from the game's data. Used through Template:Game table, which documents the parameters.
-- The data of each table is in Module:GameTable/<Name>, written by tables/*.py in IcarusWiki/WikiCode.
local p = {}

local function trimmed(value)
    value = mw.text.trim(value or "")
    return value ~= "" and value or nil
end

-- error() also puts the page into the category for script errors, so a table that no longer exists gets noticed
local function fail(message, ...)
    error("Game table: " .. message:format(...), 0)
end

local function load_table(name)
    local found, data
    if name:match("^%w+$") then
        found, data = pcall(function() return mw.loadData("Module:GameTable/" .. name) end)
    end
    if not found then
        fail('there is no table "%s"', name)
    end
    return data
end

--- How each column type shows a value.
local formats = {
    text = mw.text.nowiki,
    number = function(value) return tostring(value) end,
    list = function(value)
        local entries = {}
        for _, entry in ipairs(value) do
            entries[#entries + 1] = mw.text.nowiki(entry)
        end
        return table.concat(entries, ", ")
    end,
    lines = function(value)
        local lines = {}
        for _, line in ipairs(value) do
            lines[#lines + 1] = mw.text.nowiki(line)
        end
        return table.concat(lines, "<br>")
    end,
    item = function(value, frame) return frame:expandTemplate({ title = "Item icon", args = { value } }) end,
    creature = function(value, frame) return frame:expandTemplate({ title = "Creature icon", args = { value } }) end,
    file = function(value) return ("[[File:%s|50px|link=]]"):format(value) end,
}

local function render_table(data, frame)
    local wrapper = mw.html.create("table"):addClass("sortable wikitable"):addClass(data.class)
    if data.align then
        wrapper:css("text-align", data.align)
    end
    local header = wrapper:tag("tr")
    for _, column in ipairs(data.columns) do
        header:tag("th"):attr("data-sort-type", column.sort):wikitext(column.label)
    end
    for _, row in ipairs(data.rows) do
        local line = wrapper:tag("tr")
        for index, column in ipairs(data.columns) do
            line:tag("td"):wikitext(formats[column.type](row[index], frame))
        end
    end
    return tostring(wrapper)
end

--- pictures: list of { file name, { names of what it shows } }
local function render_pictures(pictures)
    local wrapper = mw.html.create("div")
    local list = wrapper:tag("ul")
    for _, picture in ipairs(pictures) do
        local names = {}
        for _, name in ipairs(picture[2]) do
            names[#names + 1] = mw.text.nowiki(name)
        end
        list:tag("li")
            :css({ display = "inline-block", ["vertical-align"] = "top" })
            :wikitext(("[[File:%s|center|thumb|%s]]"):format(picture[1], table.concat(names, "<br>")))
    end
    return tostring(wrapper)
end

function p.main(frame)
    local args = frame:getParent().args
    local name, group = trimmed(args[1]), trimmed(args.pictures)
    if not name then
        fail("name a table")
    end
    local data = load_table(name)
    if not group then
        return render_table(data, frame)
    end
    local pictures = data.pictures and data.pictures[group]
    if not pictures then
        fail('the table "%s" has no pictures "%s"', name, group)
    end
    return render_pictures(pictures)
end

return p
