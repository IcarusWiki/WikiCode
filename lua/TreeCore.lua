-- ============================================================================
-- Module:TreeCore - Shared utilities for Workshop and Talent tree UIs
-- ============================================================================
-- Provides canvas-based absolute positioning, SVG connection data,
-- and common string utilities.
-- ============================================================================

local core = {}

-- Only for the picture shown without JavaScript, which can't follow the wiki theme
local FALLBACK_LINE_COLOR = "#808080"
local DEFAULT_LINE_WIDTH = 2

-- -- String utilities ----------------------------------------------------

function core.trim(value)
    return tostring(value or ""):gsub("^%s+", ""):gsub("%s+$", "")
end

function core.make_tab_id(cat, idx)
    local id = tostring(cat or ""):gsub("[^%w_-]", "")
    if id == "" then
        return "tab" .. tostring(idx or "")
    end
    return id
end

-- -- Wiki pages of game items ----------------------------------------------

local function in_list(field, values)
    local quoted = {}
    for value in pairs(values) do
        quoted[#quoted + 1] = '"' .. value:gsub('[\\"]', '\\%0') .. '"'
    end
    return field .. " IN (" .. table.concat(quoted, ",") .. ")"
end

-- As the wiki writes page names: no spaces around it, and a capital first letter
local function page_title(name)
    return mw.language.getContentLanguage():ucfirst(mw.text.trim(name))
end

-- Game item names differ in their "Item_" prefix and in upper and lower case
local function item_key(name)
    return (mw.ustring.lower(name):gsub("^item_", ""))
end

--- Find the wiki page of each node through the wiki's Cargo database.
-- The page with the node's name comes first. If there is none, it's the page whose
-- item infobox (Template:ItemData) has the node's game item.
-- Uses one query per table, because pages may only check 500 titles one by one.
-- @param nodes  { [id] = { name, item (optional), reroute } }
-- @param query  Replaces mw.ext.cargo.query in tests
-- @return { [id] = page title, or false when no page exists }
function core.find_pages(nodes, query)
    query = query or (mw.ext and mw.ext.cargo and mw.ext.cargo.query)
    local pages, names = {}, {}
    for id, node in pairs(nodes) do
        if not node.reroute and node.name and node.name ~= "" then
            pages[id] = mw.text.trim(node.name)
            names[page_title(node.name)] = true
        end
    end
    if not query or not next(names) then
        return pages
    end

    local ok, rows = pcall(query, "_pageData", "_pageName=page", {
        where = "_pageNamespace=0 AND " .. in_list("_pageName", names),
        limit = 5000,
    })
    if not ok or type(rows) ~= "table" or #rows == 0 then
        return pages -- the database doesn't answer: link every node by its name
    end
    local exists = {}
    for _, row in ipairs(rows) do
        exists[row.page] = true
    end

    local wanted = {}
    for id in pairs(pages) do
        local name = page_title(nodes[id].name)
        pages[id] = exists[name] and name or false
        local item = nodes[id].item
        if not pages[id] and item then
            wanted[item] = true
            wanted["Item_" .. item] = true
        end
    end
    if not next(wanted) then
        return pages
    end

    ok, rows = pcall(query, "Itemable", "name=name,_pageName=page", {
        where = in_list("name", wanted),
        limit = 5000,
    })
    if not ok or type(rows) ~= "table" then
        return pages
    end
    local by_item = {}
    for _, row in ipairs(rows) do
        by_item[item_key(row.name)] = row.page
    end
    for id, page in pairs(pages) do
        if not page and nodes[id].item then
            pages[id] = by_item[item_key(nodes[id].item)] or false
        end
    end
    return pages
end

-- -- Canvas-based layout (absolute positioning) ---------------------------

--- Create a canvas container for absolutely-positioned nodes.
-- @param width   Canvas width in px
-- @param height  Canvas height in px
-- @return mw.html element
function core.create_canvas(width, height)
    return mw.html.create("div")
        :addClass("iww-tree-canvas")
        :css({
            ["position"]   = "relative",
            ["width"]      = width .. "px",
            ["height"]     = height .. "px",
        })
end

local function merge_intervals(intervals)
    if #intervals == 0 then
        return {}
    end

    table.sort(intervals, function(a, b)
        if a[1] == b[1] then
            return a[2] < b[2]
        end
        return a[1] < b[1]
    end)

    local merged = {
        { intervals[1][1], intervals[1][2] }
    }

    for i = 2, #intervals do
        local last = merged[#merged]
        local current = intervals[i]
        if current[1] < last[2] then
            last[2] = math.max(last[2], current[2])
        else
            merged[#merged + 1] = { current[1], current[2] }
        end
    end

    return merged
end

local function append_interval(segment_map, key, start_pos, end_pos)
    if start_pos == end_pos then
        return
    end

    if not segment_map[key] then
        segment_map[key] = {}
    end

    table.insert(segment_map[key], {
        math.min(start_pos, end_pos),
        math.max(start_pos, end_pos)
    })
end

local function build_connection_segments(nodes, connections, line_method, node_size)
    local centers = {}
    local node_visibility = {}
    local node_degrees = {}

    for _, edge in ipairs(connections) do
        node_degrees[edge.from] = (node_degrees[edge.from] or 0) + 1
        node_degrees[edge.to] = (node_degrees[edge.to] or 0) + 1
    end

    for _, item in ipairs(nodes) do
        if item.id then
            local w = item.w or node_size
            local h = item.h or node_size

            node_visibility[item.id] = not item.is_reroute
            centers[item.id] = {
                x = item.x + (w / 2),
                y = item.y + (h / 2),
            }
        end
    end

    local verticals = {}
    local horizontals = {}
    local diagonals = {}

    for _, conn in ipairs(connections) do
        local from_is_dead_end_reroute = node_visibility[conn.from] == false
            and (node_degrees[conn.from] or 0) <= 1
        local to_is_dead_end_reroute = node_visibility[conn.to] == false
            and (node_degrees[conn.to] or 0) <= 1
        if not from_is_dead_end_reroute and not to_is_dead_end_reroute then
            local from = centers[conn.from]
            local to = centers[conn.to]
            if from and to then
                local method = conn.method or line_method or "YThenX"

                if method == "YThenX" then
                    append_interval(verticals, from.x, from.y, to.y)
                    append_interval(horizontals, to.y, from.x, to.x)
                elseif method == "XThenY" then
                    append_interval(horizontals, from.y, from.x, to.x)
                    append_interval(verticals, to.x, from.y, to.y)
                else
                    table.insert(diagonals, {
                        x1 = from.x,
                        y1 = from.y,
                        x2 = to.x,
                        y2 = to.y,
                    })
                end
            end
        end
    end

    return verticals, horizontals, diagonals
end

local function get_sorted_keys(tbl)
    local keys = {}
    for key in pairs(tbl) do
        table.insert(keys, key)
    end
    table.sort(keys)
    return keys
end

local function make_line_tag(x1, y1, x2, y2, line_width)
    return tostring(
        mw.html.create("line")
            :attr("x1", tostring(x1))
            :attr("y1", tostring(y1))
            :attr("x2", tostring(x2))
            :attr("y2", tostring(y2))
            :attr("stroke", FALLBACK_LINE_COLOR)
            :attr("stroke-width", tostring(line_width or DEFAULT_LINE_WIDTH))
            :attr("stroke-linecap", "round")
    )
end

function core.add_connection_fallback(canvas, canvas_w, canvas_h, nodes, connections, line_method, node_size, line_width)
    if not canvas or not connections or #connections == 0 then
        return false
    end
    if not (mw and mw.svg and mw.svg.new) then
        return false
    end

    local verticals, horizontals, diagonals =
        build_connection_segments(nodes, connections, line_method, node_size)
    local parts = {}

    for _, x in ipairs(get_sorted_keys(verticals)) do
        local segs = merge_intervals(verticals[x])
        for _, seg in ipairs(segs) do
            parts[#parts + 1] = make_line_tag(x, seg[1], x, seg[2], line_width)
        end
    end

    for _, y in ipairs(get_sorted_keys(horizontals)) do
        local segs = merge_intervals(horizontals[y])
        for _, seg in ipairs(segs) do
            parts[#parts + 1] = make_line_tag(seg[1], y, seg[2], y, line_width)
        end
    end

    for _, diagonal in ipairs(diagonals) do
        parts[#parts + 1] = make_line_tag(
            diagonal.x1,
            diagonal.y1,
            diagonal.x2,
            diagonal.y2,
            line_width
        )
    end

    if #parts == 0 then
        return false
    end

    local image = mw.svg.new()
        :setAttribute("viewBox", string.format("0 0 %s %s", tostring(canvas_w), tostring(canvas_h)))
        :setAttribute("width", tostring(canvas_w))
        :setAttribute("height", tostring(canvas_h))
        :setAttribute("preserveAspectRatio", "none")
        :setContent(table.concat(parts))
        :setImgAttribute("class", "iww-tree-conn-fallback")
        :setImgAttribute("alt", "")
        :setImgAttribute(
            "style",
            "position:absolute;top:0;left:0;width:100%;height:100%;display:block;pointer-events:none;z-index:0;"
        )
        :toImage()

    canvas:addClass("has-conn-fallback")
    canvas:wikitext(image)
    return true
end

--- Add the search box. treeCore.js puts the text field in it and hides it until then.
function core.add_search(parent)
    local box = parent:tag("div"):addClass("iww-tree-search")
    box:tag("span"):addClass("iww-tree-search-field")
    box:tag("span"):addClass("iww-tree-search-clear")
        :attr("role", "button"):attr("tabindex", "0"):attr("aria-label", "Clear search")
        :wikitext("&times;")
    box:tag("span"):addClass("iww-tree-search-status"):attr("aria-live", "polite")
end

-- -- Parts of a node ------------------------------------------------------

--- Add a small picture on top of a node, such as the symbol of a DLC.
-- @param symbol  { label, icon } from the generated data, or nil
function core.add_symbol(node, class, symbol, size)
    if symbol and symbol.icon ~= "" then
        node:tag("span"):addClass("iww-tree-symbol"):addClass(class)
            :wikitext(string.format("[[File:%s.png|%dx%dpx|link=|alt=%s]]", symbol.icon, size, size, symbol.label))
    end
end

--- Give treeCore.js the content of a node's hover box.
-- @param info  { name, kind, desc, items, made_at, source, dlc, expansion, costs }
function core.set_hover_info(node, info)
    node:attr("data-iww-tree-info", mw.text.jsonEncode(info))
end

--- Place nodes on a canvas using absolute positioning.
-- Each node_data entry must have: x, y, and a pre-built 'element' (mw.html node).
-- @param canvas     The canvas container element
-- @param nodes      Array of { element, x, y } tables
-- @param node_size  Node size in px
function core.populate_canvas(canvas, nodes, node_size)
    for _, item in ipairs(nodes) do
        local w = item.w or node_size
        local h = item.h or node_size
        item.element:css({
            ["position"] = "absolute",
            ["left"]     = item.x .. "px",
            ["top"]      = item.y .. "px",
            ["width"]    = w .. "px",
            ["height"]   = h .. "px",
        })
        canvas:node(item.element)
    end
end

--- Attach connection data as JSON attributes for JS to render as SVG.
-- The server-rendered fallback still gets attached separately so mobile/no-JS
-- views can show connections without depending on the client redraw path.
-- @param canvas       The canvas container element
-- @param connections  Array of { from = "id", to = "id" } tables
-- @param line_method  "YThenX", "XThenY", or "ShortestDistance"
-- @param node_size    Node size in px (for center calculation)
-- @param line_width   Line width in px (optional)
function core.set_connection_data(canvas, connections, line_method, node_size, line_width)
    if not connections or #connections == 0 then
        return
    end

    -- Build JSON array manually (mw.text.jsonEncode may not be available)
    local parts = {}
    for _, conn in ipairs(connections) do
        if conn.method then
            parts[#parts + 1] = '{"from":"' .. conn.from .. '","to":"' .. conn.to .. '","method":"' .. conn.method .. '"}'
        else
            parts[#parts + 1] = '{"from":"' .. conn.from .. '","to":"' .. conn.to .. '"}'
        end
    end
    local json_str = "[" .. table.concat(parts, ",") .. "]"

    canvas:attr("data-iww-tree-connections", json_str)
    canvas:attr("data-iww-tree-node-size", tostring(node_size))
    canvas:attr("data-iww-tree-line-method", line_method or "YThenX")
    canvas:attr("data-iww-tree-line-width", tostring(line_width or DEFAULT_LINE_WIDTH))
end

return core
