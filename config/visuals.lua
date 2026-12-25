-- Central place for all graphics/sound references. Swap a PNG or edit a line here to restyle.
-- Sprite sheets: frames are laid out left-to-right, `line_length` frames per row.
-- `scale = 0.5` means the PNG is high resolution (64 px per tile).
-- All sheets are produced by tools/gen_icons.py, tools/gen_fx.py and tools/gen_tower.py.
local G = "__star-trek-phasers__/graphics/"
local S = "__star-trek-phasers__/sound/"

return {
  beam_colors = { -- per style setting (beams, impacts and disintegration are tinted with this)
    tos      = { r = 0.45, g = 0.75, b = 1.0 },
    tng      = { r = 1.0,  g = 0.6,  b = 0.15 },
    voyager  = { r = 1.0,  g = 0.45, b = 0.2 },
  },
  -- per-mode beam look: scale = beam thickness, whiten = 0..1 mix towards white
  beam_modes = {
    stun         = { scale = 0.38, whiten = 0.55 },
    kill         = { scale = 0.5,  whiten = 0.0 },
    disintegrate = { scale = 0.68, whiten = 0.15 },
    tower        = { scale = 0.75, whiten = 0.0 },
  },
  icons = {
    ["type1"]   = { path = G .. "icons/type1.png",   size = 64 },
    ["type2"]   = { path = G .. "icons/type2.png",   size = 64 },
    ["type3"]   = { path = G .. "icons/type3.png",   size = 64 },
    ["torpedo-launcher"] = { path = G .. "icons/torpedo-launcher.png", size = 64 },
    ["cell"]    = { path = G .. "icons/cell.png",    size = 64 },
    ["torpedo"] = { path = G .. "icons/torpedo.png", size = 64 },
    ["grenade"] = { path = G .. "icons/grenade.png", size = 64 },
    ["tower"]   = { path = G .. "icons/tower.png",   size = 64 },
    ["tech-1"]  = { path = G .. "technology/fazery-1.png", size = 256 },
    ["tech-2"]  = { path = G .. "technology/fazery-2.png", size = 256 },
    ["tech-3"]  = { path = G .. "technology/fazery-3.png", size = 256 },
  },
  sprites = {
    beam_body      = { filename = G .. "entity/beam/body.png",      width = 64,  height = 48,  frame_count = 8,  line_length = 8 },
    beam_core      = { filename = G .. "entity/beam/core.png",      width = 64,  height = 48,  frame_count = 8,  line_length = 8 },
    beam_start     = { filename = G .. "entity/beam/start.png",     width = 96,  height = 96,  frame_count = 8,  line_length = 8 },
    beam_end       = { filename = G .. "entity/beam/end.png",       width = 96,  height = 96,  frame_count = 8,  line_length = 8 },
    impact         = { filename = G .. "entity/fx/impact.png",      width = 128, height = 128, frame_count = 12, line_length = 6 },
    stun           = { filename = G .. "entity/fx/stun.png",        width = 64,  height = 64,  frame_count = 8,  line_length = 8 },
    disintegrate   = { filename = G .. "entity/fx/disintegrate.png", width = 128, height = 160, frame_count = 16, line_length = 8 },
    torpedo        = { filename = G .. "entity/fx/torpedo.png",     width = 64,  height = 64,  frame_count = 8,  line_length = 8 },
    photon_blast   = { filename = G .. "entity/fx/photon-explosion.png",   width = 256, height = 256, frame_count = 16, line_length = 8 },
    overload_blast = { filename = G .. "entity/fx/overload-explosion.png", width = 192, height = 192, frame_count = 16, line_length = 8 },
    -- phaser tower (all frames centred on the entity's centre on the ground)
    tower_base         = { filename = G .. "entity/tower/base.png",          width = 192, height = 192 },
    tower_base_shadow  = { filename = G .. "entity/tower/base-shadow.png",   width = 256, height = 192 },
    tower_head         = { filename = G .. "entity/tower/head.png",          width = 192, height = 192, direction_count = 64, line_length = 8 },
    tower_head_glow    = { filename = G .. "entity/tower/head-glow.png",     width = 192, height = 192, direction_count = 64, line_length = 8 },
    tower_head_shadow  = { filename = G .. "entity/tower/head-shadow.png",   width = 256, height = 192, direction_count = 64, line_length = 8 },
    tower_folded       = { filename = G .. "entity/tower/folded.png",        width = 192, height = 192, direction_count = 4, line_length = 4 },
    tower_folded_shadow = { filename = G .. "entity/tower/folded-shadow.png", width = 256, height = 192, direction_count = 4, line_length = 4 },
    tower_raise        = { filename = G .. "entity/tower/raising.png",       width = 192, height = 192, direction_count = 4, frame_count = 8, line_length = 8 },
    tower_raise_shadow = { filename = G .. "entity/tower/raising-shadow.png", width = 256, height = 192, direction_count = 4, frame_count = 8, line_length = 8 },
    tower_remnants     = { filename = G .. "entity/tower/remnants.png",      width = 192, height = 192 },
  },
  -- written by tools/gen_tower.py: where the emitter tip is, for the beam start
  tower_emitter = require("config.tower_emitter"),
  sounds = {
    ["phaser-stun"]         = { filename = S .. "phaser-stun.ogg",         volume = 0.6 },
    ["phaser-kill"]         = { filename = S .. "phaser-kill.ogg",         volume = 0.7 },
    ["phaser-disintegrate"] = { filename = S .. "phaser-disintegrate.ogg", volume = 0.8 },
    ["tower"]               = { filename = S .. "tower.ogg",               volume = 0.7 },
    ["torpedo"]             = { filename = S .. "torpedo.ogg",             volume = 0.8 },
    ["photon-explosion"]    = { filename = S .. "photon-explosion.ogg",    volume = 0.9 },
    ["overload"]            = { filename = S .. "overload.ogg",            volume = 0.9 },
    ["mode-switch"]         = { filename = S .. "mode-switch.ogg",         volume = 0.6 },
  },
}
