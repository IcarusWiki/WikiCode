local p = {}
local core = require("Module:TreeCore")
local missionData = require("Module:MissionTree/MissionData")

local FEATURE_ICONS = {
    ["New Frontiers"] = "T_FeatureLevelIcon_NewFrontiers3",
    ["Dangerous Horizons"] = "T_FeatureLevel_DH",
}

local LINE_COLOR = "#b4c78d"

local function file_redirect_url(file_name)
    if not file_name or file_name == "" then
        return ""
    end

    return "/wiki/Special:Redirect/file/" .. file_name .. ".png"
end

local function make_file_icon(file_name, size, alt_text)
    if not file_name or file_name == "" then
        return ""
    end

    return string.format(
        "[[File:%s.png|%s|link=|alt=%s]]",
        file_name,
        size,
        alt_text or ""
    )
end

local function css_key(value)
    return tostring(value or ""):lower():gsub("[^%w]+", "-"):gsub("^%-+", ""):gsub("%-+$", "")
end

local SKULLS = 4

--- Four skulls, the first `active` ones colored. The skull shape is drawn by the gadget CSS.
-- `level` picks the color: a map theme ("styx") or a mission difficulty ("hard").
local function add_skulls(parent, active, level, label)
    active = tonumber(active) or 1
    local wrap = parent:tag("span")
        :addClass("iww-mission-tree-skulls")
        :attr("role", "img")
        :attr("aria-label", label)
    if css_key(level) ~= "" then
        wrap:addClass("is-" .. css_key(level))
    end

    for i = 1, SKULLS do
        local skull = wrap:tag("span"):addClass("iww-mission-tree-skull")
        if i <= active then
            skull:addClass("is-active")
        end
    end
end

--- An icon that shows its name on hover and keyboard focus.
local function add_tooltip_icon(parent, class, icon, size, label)
    parent:tag("span")
        :addClass(class)
        :addClass("iww-tree-hover-tip")
        :attr("data-iww-tree-tooltip", label)
        :wikitext(make_file_icon(icon, size, label))
end

local function label_of(entry)
    if entry.label and entry.label ~= "" then
        return entry.label
    end
    return entry.name or ""
end

local function make_mission_node(node_id, data)
    if data.reroute then
        return mw.html.create("div")
            :attr("data-iww-tree-node-id", node_id)
            :css({ ["position"] = "absolute", ["width"] = "0", ["height"] = "0" })
    end

    local display_name = data.name ~= "" and data.name or node_id
    local page_name = data.page_name ~= "" and data.page_name or display_name

    local node = mw.html.create("div")
        :addClass("iww-tree-node")
        :addClass("iww-mission-tree-node")
        :attr("data-iww-tree-node-id", node_id)
        :attr("data-iww-mission-tree-name", mw.ustring.lower(display_name))

    local card = node:tag("div"):addClass("iww-mission-tree-node-card")

    card:tag("div"):addClass("iww-mission-tree-node-title"):wikitext(display_name)

    local body = card:tag("div"):addClass("iww-mission-tree-node-body")
    body:tag("div")
        :addClass("iww-mission-tree-node-image")
        :wikitext(make_file_icon(data.image, "240px", ""))

    local top = body:tag("div"):addClass("iww-mission-tree-node-top")
    if data.tech and data.tech ~= "" then
        top:tag("span")
            :addClass("iww-mission-tree-node-tier")
            :wikitext(data.tech:sub(1, 1))
            :tag("span"):addClass("iww-mission-tree-node-tier-number"):wikitext(data.tech:sub(2))
    end
    add_skulls(top, data.difficulty_rank, data.difficulty, "Difficulty: " .. (data.difficulty or ""))
    if data.dlc then
        add_tooltip_icon(top, "iww-mission-tree-node-dlc", data.dlc.icon, "36x36px", "Requires DLC: " .. data.dlc.label)
    end

    local left = body:tag("div"):addClass("iww-mission-tree-node-left")
    if data.unlocks and #data.unlocks > 0 then
        local unlocks = left:tag("div"):addClass("iww-mission-tree-node-unlocks")
        for _, unlock in ipairs(data.unlocks) do
            local prefix = unlock.kind == "talent" and "" or (unlock.kind == "workshop" and "Workshop: " or "Blueprint: ")
            add_tooltip_icon(unlocks, "iww-mission-tree-node-unlock", unlock.icon, "36x36px", prefix .. unlock.label)
        end
    end
    for _, reward in ipairs(data.rewards or {}) do
        local row = left:tag("div")
            :addClass("iww-mission-tree-node-reward")
            :addClass("iww-mission-tree-node-reward--" .. css_key(reward.name))
        add_tooltip_icon(row, "iww-mission-tree-node-reward-icon", reward.icon, "26x26px", label_of(reward))
        row:tag("span"):wikitext(tostring(reward.amount or ""))
    end

    local duration = body:tag("div"):addClass("iww-mission-tree-node-duration")
    if data.short_duration then
        duration:addClass("is-short")
        duration:tag("span")
            :addClass("iww-mission-tree-node-duration-warning")
            :wikitext(make_file_icon("Icon_WarningTime", "26x26px", "Short mission"))
    end
    for _, part in ipairs({ { "duration_days", "Days" }, { "duration_hours", "Hours" }, { "duration_mins", "Mins" } }) do
        local column = duration:tag("span"):addClass("iww-mission-tree-node-duration-part")
        column:tag("span")
            :addClass("iww-mission-tree-node-duration-value")
            :wikitext(string.format("%02d", tonumber(data[part[1]]) or 0))
        column:tag("span"):addClass("iww-mission-tree-node-duration-label"):wikitext(part[2])
    end

    if data.types and #data.types > 0 then
        local types = body:tag("div"):addClass("iww-mission-tree-node-types")
        for _, mission_type in ipairs(data.types) do
            add_tooltip_icon(types, "iww-mission-tree-node-type", mission_type.icon, "36x36px", label_of(mission_type))
        end
    end

    local strip = card:tag("div"):addClass("iww-mission-tree-node-strip")
    if data.effect and data.effect ~= "" then
        strip:wikitext(mw.text.trim(data.effect))
    end

    node:tag("span"):addClass("iww-tree-page-link")
        :wikitext(string.format("[[%s|%s]]", page_name, display_name))

    return node
end

--- Zoom, search and Back. common.js makes them work and puts a text field in the search box.
local function add_toolbar(parent)
    local toolbar = parent:tag("div"):addClass("iww-mission-tree-toolbar")

    local function add_button(target, class, text, label)
        target:tag("div")
            :addClass("iww-mission-tree-button")
            :addClass(class)
            :attr("role", "button")
            :attr("tabindex", "0")
            :attr("aria-label", label)
            :wikitext(text)
    end

    add_button(toolbar, "iww-mission-tree-zoom-out", "&minus;", "Zoom out")
    add_button(toolbar, "iww-mission-tree-zoom-in", "+", "Zoom in")

    local box = toolbar:tag("div"):addClass("iww-mission-tree-search-box")
    box:tag("span"):addClass("iww-mission-tree-search")
    box:tag("span"):addClass("iww-mission-tree-search-status"):attr("aria-live", "polite")
    add_button(box, "iww-mission-tree-search-clear", "&times;", "Clear search")

    add_button(toolbar, "iww-mission-tree-back-button", "Back", "Back to the maps")
end

function p.render(frame)
    local mission_styles = frame:extensionTag(
        "templatestyles", "",
        { src = "Module:MissionTree/styles.css" }
    )

    local wrapper = mw.html.create("div")
        :addClass("iww-tree-ui-wrapper")
        :addClass("iww-mission-tree-ui-wrapper")

    local default_tree = missionData.region_order[1] or ""
    local default_region = missionData.regions[default_tree] or {}
    wrapper:attr("data-iww-mission-tree-default-tab", core.make_tab_id(default_tree, 1))
    wrapper:attr("data-iww-mission-tree-default-bg-image", default_region.background_image or "")
    wrapper:attr("data-iww-mission-tree-default-bg-url", file_redirect_url(default_region.background_image or ""))

    wrapper:tag("div"):addClass("iww-mission-tree-ui-background")

    local selector = wrapper:tag("div"):addClass("iww-mission-tree-selector-surface")
    local selector_grid = selector:tag("div"):addClass("iww-mission-tree-selector-grid")

    for i, tree_name in ipairs(missionData.region_order) do
        local region = missionData.regions[tree_name]
        if region then
            local selector_shell = selector_grid:tag("div")
                :addClass("iww-mission-tree-selector-shell")

            selector_shell:tag("div"):addClass("iww-mission-tree-selector-world-label")
                :wikitext(string.upper(region.label) .. ".")

            local selector_card = selector_shell:tag("div")
                :addClass("iww-mission-tree-selector-card")
                :attr("role", "button")
                :attr("tabindex", "0")
                :attr("data-iww-mission-tree-tab", core.make_tab_id(tree_name, i))
                :attr("data-iww-mission-tree-bg-image", region.background_image or "")
                :attr("data-iww-mission-tree-bg-url", file_redirect_url(region.background_image or ""))

            if i == 1 then
                selector_card:addClass("active")
            end

            local preview = selector_card:tag("span"):addClass("iww-mission-tree-selector-preview")
            if region.selector_image ~= "" then
                preview:tag("span")
                    :addClass("iww-mission-tree-selector-preview-media")
                    :wikitext(make_file_icon(region.selector_image, "300x405px", region.label .. " terrain"))
            else
                preview:addClass("is-empty")
            end

            local copy = selector_card:tag("span"):addClass("iww-mission-tree-selector-copy")
            local top = copy:tag("span"):addClass("iww-mission-tree-selector-top")
            local count = top:tag("span"):addClass("iww-mission-tree-selector-count")
            local count_icon = count:tag("span"):addClass("iww-mission-tree-selector-count-icon")
            count_icon:wikitext(make_file_icon("Icon_Missions", "26x26px", "Missions"))
            count:tag("span"):addClass("iww-mission-tree-selector-count-text")
                :wikitext(tostring(region.mission_count))
            add_skulls(top, region.selector_difficulty, region.theme, "Map difficulty")

            if region.selector_description and region.selector_description ~= "" then
                copy:tag("span"):addClass("iww-mission-tree-selector-desc")
                    :wikitext(region.selector_description)
            end

            local bottom = copy:tag("span"):addClass("iww-mission-tree-selector-bottom")
            if region.feature and region.feature ~= "" then
                local feature = bottom:tag("span"):addClass("iww-mission-tree-selector-feature")
                local feature_icon = FEATURE_ICONS[region.feature]
                if feature_icon then
                    feature:tag("span")
                        :addClass("iww-mission-tree-selector-feature-icon")
                        :wikitext(make_file_icon(feature_icon, "18x18px", region.feature))
                end
                feature:tag("span")
                    :addClass("iww-mission-tree-selector-feature-label")
                    :wikitext(string.upper(region.feature))
            end
        end
    end

    local detail = wrapper:tag("div"):addClass("iww-mission-tree-detail-surface")
    detail:tag("div"):addClass("iww-mission-tree-detail-corners")
    add_toolbar(detail)

    local content_area = detail:tag("div"):addClass("iww-tree-content-area")

    local conns_by_tree = {}
    for _, conn in ipairs(missionData.connections) do
        local from_node = missionData.nodes[conn.from]
        if from_node then
            local tree = from_node.tree
            if not conns_by_tree[tree] then
                conns_by_tree[tree] = {}
            end
            table.insert(conns_by_tree[tree], conn)
        end
    end

    for i, tree_name in ipairs(missionData.region_order) do
        local region = missionData.regions[tree_name]
        if region then
            local view = content_area:tag("div")
                :addClass("iww-tree-view")
                :addClass("iww-mission-tree-view")
                :attr("data-iww-tree-tab", core.make_tab_id(tree_name, i))
                :attr("data-iww-mission-tree-bg-image", region.tree_background or "")
                :attr("data-iww-mission-tree-bg-url", file_redirect_url(region.tree_background or ""))
                :attr("data-iww-mission-tree-theme", region.theme or "")

            if i == 1 then
                view:addClass("active")
            end

            view:tag("div"):addClass("iww-tree-section-title"):wikitext(region.label)

            local canvas = core.create_canvas(region.canvas_w, region.canvas_h)
            local tree_nodes = {}

            for node_id, node_data in pairs(missionData.nodes) do
                if node_data.tree == tree_name then
                    local element = make_mission_node(node_id, node_data)
                    local item = {
                        id = node_id,
                        element = element,
                        x = node_data.x,
                        y = node_data.y,
                    }
                    if node_data.w then
                        item.w = node_data.w
                    end
                    if node_data.h then
                        item.h = node_data.h
                    end
                    if node_data.reroute then
                        item.is_reroute = true
                    end
                    table.insert(tree_nodes, item)
                end
            end

            -- Left to right, so keyboard users move through the tree in reading order
            table.sort(tree_nodes, function(a, b)
                if a.x ~= b.x then
                    return a.x < b.x
                elseif a.y ~= b.y then
                    return a.y < b.y
                end
                return a.id < b.id
            end)

            local tree_conns = conns_by_tree[tree_name] or {}
            if #tree_conns > 0 then
                core.add_connection_fallback(
                    canvas,
                    region.canvas_w,
                    region.canvas_h,
                    tree_nodes,
                    tree_conns,
                    region.line_method,
                    region.node_size,
                    LINE_COLOR
                )
            end

            core.populate_canvas(canvas, tree_nodes, region.node_size)

            if #tree_conns > 0 then
                core.set_connection_data(
                    canvas,
                    tree_conns,
                    region.line_method,
                    region.node_size
                )
            end

            view:node(canvas)
        end
    end

    return mission_styles .. tostring(wrapper) .. "[[Category:Pages using TreeCore]]"
end

return p
