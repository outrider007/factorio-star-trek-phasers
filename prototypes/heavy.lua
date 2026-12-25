-- Torpedo launcher + photon torpedo, overload grenade, phaser tower.
-- Guns/capsules/items are copied from vanilla (rocket launcher, grenade, laser turret) so the non-visual
-- field structure stays valid; every visual is replaced with this mod's own sprites (config/visuals.lua).
local U = require("prototypes.util")
local A = U.anim
local copy = table.deepcopy
local raw = data.raw

-- Replace every `projectile = "<x>"` found anywhere inside an action table.
local function retarget(tbl, new_name)
  if type(tbl) ~= "table" then return end
  if type(tbl.projectile) == "string" then tbl.projectile = new_name end
  for _, v in pairs(tbl) do retarget(v, new_name) end
end

-- Area blast with splash damage.
local function blast(amount, radius, dmg_type, explosion)
  return {
    type = "direct",
    action_delivery = { type = "instant", target_effects = {
      { type = "create-entity", entity_name = explosion },
      { type = "create-entity", entity_name = "big-scorchmark-tintable", check_buildability = true },
      { type = "nested-result", action = {
        type = "area", radius = radius, force = "not-same",
        action_delivery = { type = "instant", target_effects = {
          { type = "damage", damage = { amount = amount, type = dmg_type } },
        } } } },
    } },
  }
end

-- ===== explosions
local torp_r = U.s("torpedo-splash-radius")
local gren_r = U.s("grenade-radius")
data:extend({
  { type = "explosion", name = "fazery-photon-explosion", flags = { "not-on-map" }, hidden = true,
    -- sheet frame is 256 px = 4 tiles at scale 0.5; scale so the fireball roughly matches the splash
    animations = A("photon_blast", { blend_mode = "additive", draw_as_glow = true, animation_speed = 0.45,
                                     scale = math.max(0.4, torp_r * 0.36) }),
    light = { intensity = 1, size = torp_r * 5, color = { r = 1, g = 0.45, b = 0.2 } },
    sound = U.sound("photon-explosion"), height = 0 },
  { type = "explosion", name = "fazery-overload-explosion", flags = { "not-on-map" }, hidden = true,
    animations = A("overload_blast", { blend_mode = "additive", draw_as_glow = true, animation_speed = 0.45,
                                       scale = math.max(0.4, gren_r * 0.45) }),
    light = { intensity = 1, size = gren_r * 4, color = { r = 1, g = 0.7, b = 0.35 } },
    sound = U.sound("overload"), height = 0 },
})

-- ===== Photon torpedo + launcher
local torpedo_projectile = {
  type = "projectile", name = "fazery-torpedo-projectile", flags = { "not-on-map" }, hidden = true,
  acceleration = 0.012, turn_speed = 0.004, turning_speed_increases_exponentially_with_projectile_speed = true,
  action = blast(U.s("torpedo-damage"), torp_r, "explosion", "fazery-photon-explosion"),
  animation = A("torpedo", { blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5 }),
  light = { intensity = 0.8, size = 8, color = { r = 1, g = 0.35, b = 0.15 } },
}

local torpedo = copy(raw.ammo["rocket"])
torpedo.name = "fazery-torpedo"
torpedo.icon = nil; torpedo.icon_size = nil
torpedo.icons = U.icon("torpedo")
torpedo.ammo_category = "fazery-torpedo"
torpedo.order = "z[fazery]-b[torpedo]"
retarget(torpedo.ammo_type, torpedo_projectile.name)

local launcher = copy(raw.gun["rocket-launcher"])
launcher.name = "fazery-torpedo-launcher"
launcher.icon = nil; launcher.icon_size = nil
launcher.icons = U.icon("torpedo-launcher")
launcher.order = "z[fazery]-4[torpedo-launcher]"
launcher.attack_parameters.ammo_category = "fazery-torpedo"
launcher.attack_parameters.cooldown = U.s("torpedo-cooldown")
launcher.attack_parameters.range = U.s("torpedo-range")
launcher.attack_parameters.sound = U.sound("torpedo")

-- ===== Overload grenade
local grenade_projectile = copy(raw.projectile["grenade"])
grenade_projectile.name = "fazery-overload-grenade-projectile"
grenade_projectile.action = blast(U.s("grenade-damage"), gren_r, "laser", "fazery-overload-explosion")
U.tint_all(grenade_projectile.animation, { r = 1, g = 0.75, b = 0.45, a = 1 })
grenade_projectile.light = { intensity = 0.6, size = 5, color = { r = 1, g = 0.6, b = 0.25 } }

local grenade = copy(raw.capsule["grenade"])
grenade.name = "fazery-overload-grenade"
grenade.icon = nil; grenade.icon_size = nil
grenade.icons = U.icon("grenade")
grenade.order = "z[fazery]-c[overload-grenade]"
retarget(grenade.capsule_action, grenade_projectile.name)

-- ===== Phaser tower (electric turret) with its own sprites
-- All tower frames share one layout: the entity centre sits at a fixed pixel inside the frame, so every
-- layer gets the same shift (shadows have a wider frame and their own shift). Both come from gen_tower.py.
local E = U.visuals.tower_emitter
local function main(id, extra)
  local t = { shift = E.shift }
  for k, v in pairs(extra or {}) do t[k] = v end
  return A(id, t)
end
local function shadow(id, extra)
  local t = { shift = E.shadow_shift, draw_as_shadow = true }
  for k, v in pairs(extra or {}) do t[k] = v end
  return A(id, t)
end

local tower = copy(raw["electric-turret"]["laser-turret"])
tower.name = "fazery-tower"
tower.icon = nil; tower.icon_size = nil
tower.icons = U.icon("tower")
tower.minable = { mining_time = 0.5, result = "fazery-tower" }
tower.fast_replaceable_group = nil
tower.corpse = "fazery-tower-remnants"
tower.folded_animation = { layers = { main("tower_folded"), shadow("tower_folded_shadow") } }
tower.preparing_animation = { layers = { main("tower_raise"), shadow("tower_raise_shadow") } }
tower.folding_animation = { layers = {
  main("tower_raise", { run_mode = "backward" }), shadow("tower_raise_shadow", { run_mode = "backward" }) } }
tower.prepared_animation = { layers = { main("tower_head"), shadow("tower_head_shadow") } }
tower.energy_glow_animation = main("tower_head_glow", { blend_mode = "additive", draw_as_glow = true,
                                                         tint = U.mode_tint("tower") })
tower.glow_light_intensity = 0.6
tower.graphics_set = { base_visualisation = { animation = { layers = {
  main("tower_base", { priority = "high" }), shadow("tower_base_shadow"),
} } } }
tower.energy_source.buffer_capacity = (U.s("tower-power-kw") * 1.1) .. "kJ"
tower.energy_source.input_flow_limit = (U.s("tower-power-kw") * 12) .. "kW"

local ap = tower.attack_parameters
ap.range = U.s("tower-range")
ap.cooldown = U.s("tower-cooldown")
ap.damage_modifier = 1 -- the setting is the real damage per shot
ap.sound = U.sound("tower")
ap.source_direction_count = 64
ap.source_offset = { 0, -E.ground_offset }
ap.ammo_type.energy_consumption = U.s("tower-power-kw") .. "kJ"
local delivery = ap.ammo_type.action.action_delivery
delivery.beam = "fazery-beam-tower"
delivery.max_length = U.s("tower-range") + 2
delivery.duration = math.max(8, math.min(30, U.s("tower-cooldown")))
delivery.source_offset = { 0, -E.height }

local remnants = {
  type = "corpse", name = "fazery-tower-remnants", icons = U.icon("tower"),
  flags = { "placeable-neutral", "not-on-map" }, hidden_in_factoriopedia = true,
  subgroup = "defensive-structure-remnants", order = "a-c-b",
  selection_box = { { -1, -1 }, { 1, 1 } }, tile_width = 2, tile_height = 2,
  selectable_in_game = false, time_before_removed = 60 * 60 * 15,
  expires = false, final_render_layer = "remnants", remove_on_tile_placement = false,
  animation = main("tower_remnants", { direction_count = 1 }),
}

local tower_item = copy(raw.item["laser-turret"])
tower_item.name = "fazery-tower"
tower_item.icon = nil; tower_item.icon_size = nil
tower_item.icons = U.icon("tower")
tower_item.place_result = "fazery-tower"
tower_item.order = "z[fazery]-d[tower]"

data:extend({ torpedo_projectile, torpedo, launcher, grenade_projectile, grenade, tower, tower_item, remnants })
