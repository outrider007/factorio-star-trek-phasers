-- Phaser guns and cells. The beam is NOT baked into the ammo: the ammo only fires a script
-- effect, and scripts/modes.lua spawns the beam matching the player's current mode.
local U = require("prototypes.util")

local function script_ammo(id)
  return {
    target_type = "direction",
    action = { type = "direct", action_delivery = { type = "instant",
      target_effects = { { type = "script", effect_id = id } } } },
  }
end

data:extend({
  { type = "ammo", name = "fazery-cell", icons = U.icon("cell"),
    subgroup = "ammo", order = "z[fazery]-a[cell]", stack_size = 100,
    ammo_category = "fazery-cell", magazine_size = U.s("cell-shots"),
    ammo_type = script_ammo("fazery-fire") },
})

-- Hidden ammo refilled by scripts/grid_ammo.lua from the armor's equipment grid batteries.
-- Same ammo category as the cell, so every phaser accepts it; real cells always have priority.
if U.s_bool("grid-ammo") then
  data:extend({
    { type = "ammo", name = "fazery-grid-charge", icons = U.icon("cell"),
      hidden = true, hidden_in_factoriopedia = true, subgroup = "ammo", order = "z[fazery]-z[grid]",
      stack_size = 1, ammo_category = "fazery-cell", magazine_size = math.floor(U.s("grid-charge-shots")),
      ammo_type = script_ammo("fazery-fire") },
  })
end

for i, t in ipairs({ "type1", "type2", "type3" }) do
  data:extend({
    { type = "gun", name = "fazery-" .. t, icons = U.icon(t), subgroup = "gun",
      order = "z[fazery]-" .. i .. "[" .. t .. "]", stack_size = 1,
      attack_parameters = {
        type = "projectile", ammo_category = "fazery-cell",
        cooldown = U.s(t .. "-cooldown"), movement_slow_down_factor = 0.4,
        range = U.s(t .. "-range"),
      } },
  })
end
