local U = require("prototypes.util")
local mult = U.s("research-cost-multiplier")
-- Ingredients are replaced by the SE astronomic pack in prototypes/compat.lua when SE is present.
local function tech(name, icon, recipes, count, prereq)
  data:extend({ {
    type = "technology", name = name, icons = U.icon(icon),
    effects = (function()
      local e = {}
      for _, r in ipairs(recipes) do e[#e + 1] = { type = "unlock-recipe", recipe = r } end
      return e
    end)(),
    prerequisites = prereq,
    unit = { count = math.max(1, math.floor(count * mult)), time = 30,
             ingredients = { { "automation-science-pack", 1 } } },
    order = "z[fazery]-" .. name,
  } })
end
tech("fazery-phasers", "tech-1", { "fazery-cell", "fazery-type1", "fazery-type2" }, 100, {})
tech("fazery-compression-phasers", "tech-2", { "fazery-type3", "fazery-overload-grenade" }, 200, { "fazery-phasers" })
tech("fazery-photon-weapons", "tech-3", { "fazery-torpedo-launcher", "fazery-torpedo", "fazery-tower" }, 300,
     { "fazery-compression-phasers" })
