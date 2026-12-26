local U = require("prototypes.util")
local m = U.s("recipe-cost-multiplier")
-- Entries marked `fixed` (a weapon that is upgraded) are not scaled; otherwise the multiplier would compound
-- from one phaser type to the next.
local function scale(list)
  local out = {}
  for _, i in ipairs(list) do
    out[#out + 1] = { type = "item", name = i[1], amount = i.fixed and i[2] or math.max(1, math.floor(i[2] * m)) }
  end
  return out
end
local function recipe(name, ings, time, count)
  data:extend({ { type = "recipe", name = name, enabled = false, energy_required = time,
    ingredients = scale(ings), results = { { type = "item", name = name, amount = count or 1 } } } })
end
recipe("fazery-cell",  { { "battery", 1 }, { "electronic-circuit", 2 }, { "copper-plate", 2 } }, 3, 2)
recipe("fazery-type1", { { "steel-plate", 4 }, { "electronic-circuit", 6 }, { "battery", 2 } }, 5)
recipe("fazery-type2", { { "fazery-type1", 1, fixed = true }, { "steel-plate", 6 }, { "advanced-circuit", 4 } }, 8)
recipe("fazery-type3", { { "fazery-type2", 1, fixed = true }, { "steel-plate", 15 }, { "advanced-circuit", 10 } }, 12)
recipe("fazery-overload-grenade", { { "explosives", 5 }, { "battery", 3 }, { "advanced-circuit", 3 } }, 8)
recipe("fazery-torpedo-launcher", { { "steel-plate", 20 }, { "advanced-circuit", 15 }, { "engine-unit", 4 } }, 15)
recipe("fazery-torpedo", { { "explosives", 10 }, { "battery", 4 }, { "advanced-circuit", 4 }, { "steel-plate", 4 } }, 10)
recipe("fazery-tower", { { "laser-turret", 1, fixed = true }, { "advanced-circuit", 20 }, { "battery", 10 }, { "steel-plate", 20 } }, 20)
