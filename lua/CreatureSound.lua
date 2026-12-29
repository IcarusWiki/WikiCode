--- The button that plays a creature's bestiary sound, for the corner of the picture in the infoboxes.
-- {{#invoke:CreatureSound|button}} goes behind the picture. It shows nothing if the article's creature
-- has no sound, or if the sound file isn't on the wiki yet.
local p = {}

function p.button(frame)
    -- Translations are subpages, such as Moa/pt-br
    local article = mw.title.getCurrentTitle().text:match("^[^/]+")
    local file = mw.loadData("Module:CreatureSound/Data")[article]
    if not file then
        return ""
    end
    -- .exists, not .file.exists: only this makes the wiki refresh the article when the file is uploaded later
    if not mw.title.makeTitle("File", file).exists then
        return ""
    end
    return frame:extensionTag("templatestyles", "", { src = "Module:CreatureSound/styles.css" })
        .. '<span class="iww-creature-sound">'
        .. frame:extensionTag("ab", file, { preload = "none" })
        .. "</span>"
end

return p
