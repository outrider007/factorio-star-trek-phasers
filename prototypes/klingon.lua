-- Optional Klingon (tlhIngan Hol) display names. Off by default; see the two startup settings.
-- A name is composed as "<Klingon word> (<name in the player's own language>)", so the bracket follows whatever
-- language the player uses. Safe mode uses dictionary words, experimental mode the author's own compounds.
local U = require("prototypes.util")
if not U.s_bool("klingon") then return end

local section = U.s_bool("klingon-experimental") and "fazery-tlh-x" or "fazery-tlh"
-- where the normal (translated) name of each prototype kind lives
local NATIVE = { item = "item-name", gun = "item-name", ammo = "item-name", capsule = "item-name",
                 ["electric-turret"] = "entity-name", technology = "technology-name",
                 ["ammo-category"] = "ammo-category-name" }

for _, e in ipairs(require("config.klingon")) do
  local kind, id = e[1], e[2]
  local proto = data.raw[kind] and data.raw[kind][id]
  if proto then
    proto.localised_name = { "", { section .. "." .. id }, " (", { NATIVE[kind] .. "." .. id }, ")" }
  end
end
