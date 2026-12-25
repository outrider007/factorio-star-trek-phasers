-- Run in data-final-fixes: adapt to Space Exploration / Krastorio 2 if loaded.
-- Unlock science: the first in-space pack (Space science pack), available right after reaching
-- Nauvis orbit. Overridable: change SPACE_PACK / SPACE_TECH if SE renames them.
local C = {}
local SPACE_PACK = "space-science-pack"
local SPACE_TECH = "space-science-pack"

function C.apply()
  if not (mods and mods["space-exploration"]) then return end
  if not data.raw.tool[SPACE_PACK] then
    log("[fazery] " .. SPACE_PACK .. " not found; keeping default science")
    return
  end
  for _, t in ipairs({ "fazery-phasers", "fazery-compression-phasers", "fazery-photon-weapons" }) do
    data.raw.technology[t].unit.ingredients = { { SPACE_PACK, 1 } }
  end
  if data.raw.technology[SPACE_TECH] then
    local list = data.raw.technology["fazery-phasers"].prerequisites
    list[#list + 1] = SPACE_TECH
  end
end
return C
