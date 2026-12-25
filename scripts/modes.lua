-- Per-player phaser mode (stun / kill / disintegrate). State lives in `storage` (multiplayer-safe).
local M = {}

M.modes = {
  fazery_type1 = { "stun", "kill" },
  fazery_type2 = { "stun", "kill", "disintegrate" },
  fazery_type3 = { "stun", "kill", "disintegrate" },
}
local GUN_KEY = { ["fazery-type1"] = "fazery_type1", ["fazery-type2"] = "fazery_type2",
                  ["fazery-type3"] = "fazery_type3" }

function M.init() storage.fazery_modes = storage.fazery_modes or {} end

local function player_modes(index)
  storage.fazery_modes = storage.fazery_modes or {}
  storage.fazery_modes[index] = storage.fazery_modes[index] or {}
  return storage.fazery_modes[index]
end

--- Returns the gun key ("fazery_type2") of the gun the player currently holds, or nil.
function M.held_gun(player)
  local char = player.character
  if not (char and char.valid) then return nil end
  local inv = char.get_inventory(defines.inventory.character_guns)
  if not inv then return nil end
  local stack = inv[char.selected_gun_index]
  if stack and stack.valid_for_read then return GUN_KEY[stack.name], stack.name end
  return nil
end

function M.get_mode(player, key)
  local list = M.modes[key]
  local mode = player_modes(player.index)[key]
  for _, m in ipairs(list) do if m == mode then return mode end end
  return "kill"
end

--- Locale section for mode names: normal, Klingon (safe words) or experimental Klingon.
local function mode_section()
  local s = settings.startup
  if s["fazery-klingon"].value then
    return s["fazery-klingon-experimental"].value and "fazery-mode-tlh-x" or "fazery-mode-tlh"
  end
  return "fazery-mode"
end

--- Localised mode name; in Klingon mode "<Klingon> (<name in the player's language>)".
local function mode_text(section, mode)
  if section == "fazery-mode" then return { section .. "." .. mode } end
  return { "", { section .. "." .. mode }, " (", { "fazery-mode." .. mode }, ")" }
end

function M.cycle(player)
  local key, gun_name = M.held_gun(player)
  if not key then return end
  local list, current = M.modes[key], M.get_mode(player, key)
  local nexti = 1
  for i, m in ipairs(list) do if m == current then nexti = i % #list + 1 end end
  local new = list[nexti]
  player_modes(player.index)[key] = new
  local section = mode_section()
  player.create_local_flying_text{
    text = mode_text(section, new), create_at_cursor = true }
  player.play_sound{ path = "fazery-mode-switch" }
  local gun_proto = prototypes.item[gun_name]
  player.print({ section .. ".changed", gun_proto and gun_proto.localised_name or gun_name, mode_text(section, new) })
end

-- ===== Firing ==============================================================================
-- The ammo only raises a script trigger; damage is applied here so that the stun / kill /
-- disintegrate mode can change it. The beam entity is purely visual.

local function cfg(name) return settings.startup["fazery-" .. name].value end

local BEAM = { stun = "fazery-beam-stun", kill = "fazery-beam-kill", disintegrate = "fazery-beam-disintegrate" }
local STICKY = { unit = true, character = true, car = true, ["spider-vehicle"] = true }
local SOURCE_OFFSET = { 0, -1.0 } -- roughly the character's hand height

local function is_target(source, e)
  return e and e.valid and e ~= source and e.is_entity_with_health and e.health and e.health > 0
    and source.force.is_enemy(e.force)
end

--- Event target if it is a valid enemy in range, otherwise the first enemy along the aim line.
local function find_target(source, event, range)
  local s = source.position
  local t = event.target_entity
  if is_target(source, t) then
    local dx, dy = t.position.x - s.x, t.position.y - s.y
    if dx * dx + dy * dy <= (range + 2) ^ 2 then return t end
  end
  local tp = event.target_position
  if not tp then return nil end
  local dx, dy = tp.x - s.x, tp.y - s.y
  local len = math.sqrt(dx * dx + dy * dy)
  if len < 0.01 then return nil end
  dx, dy = dx / len, dy / len
  local surface = source.surface
  for d = 0.5, range, 0.5 do
    local found = surface.find_entities_filtered{
      position = { s.x + dx * d, s.y + dy * d }, radius = 0.8, is_military_target = true }
    for _, e in pairs(found) do
      if is_target(source, e) then return e end
    end
  end
  return nil
end

local function aim_end(source, event, range)
  local s, tp = source.position, event.target_position or source.position
  local dx, dy = tp.x - s.x, tp.y - s.y
  local len = math.sqrt(dx * dx + dy * dy)
  if len <= range or len < 0.01 then return tp end
  return { x = s.x + dx / len * range, y = s.y + dy / len * range }
end

local function hit(source, target, amount, mode)
  local surface, force = source.surface, source.force
  local pos = target.position
  local name = target.name
  if mode == "stun" and STICKY[target.type] then
    surface.create_entity{ name = "fazery-stun-sticker", position = pos, target = target, force = force }
  end
  target.damage(amount, force, "laser", source, source)
  if mode == "disintegrate" then
    local r = cfg("disintegrate-splash-radius")
    if r > 0 then
      for _, e in pairs(surface.find_entities_filtered{ position = pos, radius = r, is_military_target = true }) do
        if e ~= target and is_target(source, e) then e.damage(amount * 0.5, force, "laser", source, source) end
      end
    end
    if not target.valid then -- vaporised
      surface.create_entity{ name = "fazery-disintegrate-effect", position = pos }
    else
      surface.create_entity{ name = "fazery-impact-disintegrate", position = pos }
    end
  else
    surface.create_entity{ name = "fazery-impact-" .. mode, position = pos }
  end
  return name
end

--- Called from on_script_trigger_effect for "fazery-fire".
function M.fire(event)
  local source = event.source_entity
  if not (source and source.valid and source.type == "character" and source.player) then return end
  local player = source.player
  local key, gun_name = M.held_gun(player)
  if not key then return end
  local t = gun_name:sub(8) -- "fazery-type2" -> "type2"
  local mode = M.get_mode(player, key)
  local range = cfg(t .. "-range")
  local surface = source.surface

  local target = find_target(source, event, range)
  local beam = { name = BEAM[mode], position = source.position, source = source, force = source.force,
                 source_offset = SOURCE_OFFSET, duration = 10 }
  if target then beam.target = target else beam.target_position = aim_end(source, event, range) end
  surface.create_entity(beam)
  surface.play_sound{ path = "fazery-phaser-" .. mode, position = source.position }

  if target then
    local mult = ({ stun = cfg("stun-damage-multiplier"), kill = 1,
                    disintegrate = cfg("disintegrate-damage-multiplier") })[mode]
    local bonus = 1 + source.force.get_ammo_damage_modifier("laser") -- energy weapon research (vanilla/K2/SE)
    hit(source, target, cfg(t .. "-damage") * mult * bonus, mode)
  end
end

return M
