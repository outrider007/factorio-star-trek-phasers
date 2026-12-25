-- Phaser beams (visual), stun sticker, impact / disintegration effects and sound prototypes.
local U = require("prototypes.util")
local A = U.anim

-- ===== sounds (played from control.lua by name)
for id, _ in pairs(U.visuals.sounds) do
  data:extend({ { type = "sound", name = "fazery-" .. id, filename = U.visuals.sounds[id].filename,
                  volume = U.visuals.sounds[id].volume, category = "game-effect",
                  aggregation = { max_count = 4, remove = true, count_already_playing = true } } })
end

-- ===== beams
local function beam_graphics(mode)
  local tint = U.mode_tint(mode)
  local sc = U.visuals.beam_modes[mode].scale
  local function body()
    return { layers = {
      A("beam_body", { tint = tint, scale = sc, blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5 }),
      A("beam_core", { scale = sc, blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5 }),
    } }
  end
  return {
    beam = {
      start  = A("beam_start", { tint = tint, scale = sc * 0.9, blend_mode = "additive", draw_as_glow = true, animation_speed = 0.6 }),
      ending = A("beam_end",   { tint = tint, scale = sc * 1.1, blend_mode = "additive", draw_as_glow = true, animation_speed = 0.6 }),
      head = body(), tail = body(), body = { body() },
      render_layer = "projectile",
    },
  }
end

local function beam(name, mode, action)
  return {
    type = "beam", name = name, flags = { "not-on-map" }, hidden = true,
    width = 0.5, damage_interval = 20, random_target_offset = false,
    action_triggered_automatically = false, action = action,
    graphics_set = beam_graphics(mode),
  }
end

local c = U.beam_color()
local light = { intensity = 0.6, size = 6, color = { r = c.r, g = c.g, b = c.b } }

data:extend({
  -- hand phasers: purely visual, damage is applied by scripts/modes.lua
  beam("fazery-beam-stun", "stun"),
  beam("fazery-beam-kill", "kill"),
  beam("fazery-beam-disintegrate", "disintegrate"),
  -- tower: damage triggered by the turret once per shot
  beam("fazery-beam-tower", "tower", { type = "direct", action_delivery = { type = "instant", target_effects = {
    { type = "damage", damage = { amount = U.s("tower-damage"), type = "laser" } },
    { type = "create-entity", entity_name = "fazery-impact-kill" },
  } } }),
})

-- ===== stun sticker (slows the target, crackling blue-white sparks)
data:extend({
  { type = "sticker", name = "fazery-stun-sticker", flags = { "not-on-map" }, hidden = true,
    duration_in_ticks = math.floor(U.s("stun-duration") * 60),
    target_movement_modifier = 0.2, vehicle_speed_modifier = 0.3,
    animation = A("stun", { blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5, scale = 0.6 }),
    single_particle = true },
})

-- ===== one-shot effects
local function fx(name, sprite, extra)
  local anim = A(sprite, { blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5 })
  for k, v in pairs(extra.anim or {}) do anim[k] = v end
  return { type = "explosion", name = name, flags = { "not-on-map" }, hidden = true,
           animations = anim, light = extra.light, sound = extra.sound, height = extra.height or 0.4 }
end

data:extend({
  fx("fazery-impact-stun", "impact", { anim = { tint = U.mode_tint("stun"), scale = 0.3 }, light = light }),
  fx("fazery-impact-kill", "impact", { anim = { tint = U.mode_tint("kill"), scale = 0.4 }, light = light }),
  fx("fazery-impact-disintegrate", "impact", { anim = { tint = U.mode_tint("disintegrate"), scale = 0.55 }, light = light }),
  fx("fazery-disintegrate-effect", "disintegrate", {
    anim = { tint = U.mode_tint("disintegrate"), animation_speed = 0.4, shift = { 0, -0.5 } },
    light = { intensity = 0.9, size = 10, color = { r = c.r, g = c.g, b = c.b } }, height = 0 }),
})
