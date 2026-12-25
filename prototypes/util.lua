local U = {}
local S = settings.startup
U.visuals = require("config.visuals")

function U.s(name) return S["fazery-" .. name].value end
function U.s_bool(name) return S["fazery-" .. name].value == true end

function U.beam_color()
  return U.visuals.beam_colors[S["fazery-beam-style"].value]
end

--- Beam colour for a mode: style colour mixed towards white by the mode's `whiten`.
function U.mode_tint(mode)
  local c, w = U.beam_color(), U.visuals.beam_modes[mode].whiten
  return { r = c.r + (1 - c.r) * w, g = c.g + (1 - c.g) * w, b = c.b + (1 - c.b) * w, a = 1 }
end

function U.icon(id)
  local i = U.visuals.icons[id]
  return { { icon = i.path, icon_size = i.size } }
end

--- Builds an Animation / RotatedAnimation table from a sprite spec in config/visuals.lua.
function U.anim(id, extra)
  local spec = U.visuals.sprites[id]
  local a = { scale = 0.5, priority = "medium" }
  for k, v in pairs(spec) do a[k] = v end
  for k, v in pairs(extra or {}) do a[k] = v end
  return a
end

--- Sound definition by id.
function U.sound(id, extra)
  local snd = {}
  for k, v in pairs(U.visuals.sounds[id]) do snd[k] = v end
  for k, v in pairs(extra or {}) do snd[k] = v end
  return snd
end

--- Recursively set tint on every animation-like table.
function U.tint_all(t, tint)
  if type(t) ~= "table" then return end
  if t.filename or t.layers then t.tint = tint end
  for _, v in pairs(t) do if type(v) == "table" then U.tint_all(v, tint) end end
end
return U
