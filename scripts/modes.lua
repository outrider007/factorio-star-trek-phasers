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

local AIM_HALF = 0.6 -- half-width of the beam's hit box, so slightly inaccurate aim still hits

local function is_target(source, e)
  return e and e.valid and e ~= source and e.is_entity_with_health and e.health and e.health > 0
    and source.force.is_enemy(e.force)
end

--- Enemy forces of `force`: list for the search filter, and a set of those that belong to players (PvP).
local function enemy_forces(force)
  local list, pvp = {}, {}
  for _, f in pairs(game.forces) do
    if force.is_enemy(f) then
      list[#list + 1] = f.name
      if #f.players > 0 then pvp[f.name] = true end
    end
  end
  return list, pvp
end

--- Can the beam hit `e` without it being under the cursor? Military targets always; other player's buildings
--- only if they are solid (walls, chests, machines - not belts or rails lying on the ground).
local function blocks_beam(e, pvp)
  if e.is_military_target then return true end
  return pvp[e.force.name] and e.prototype.collision_mask.layers["player"] or false
end

--- Enemies whose collision box touches the square around (x, y). An `area` search matches collision boxes;
--- `position` + `radius` would only match centres and miss the edges of nests and other big entities.
local function enemies_near(source, x, y, half, forces, pvp)
  local out = {}
  if #forces == 0 then return out end -- an empty filter must not turn into "any force"
  for _, e in pairs(source.surface.find_entities_filtered{
    area = { { x - half, y - half }, { x + half, y + half } }, force = forces }) do
    if is_target(source, e) and blocks_beam(e, pvp) then out[#out + 1] = e end
  end
  return out
end

--- Distance from a point to the edge of the entity's collision box (0 inside).
local function box_distance(e, x, y)
  local b = e.bounding_box
  local dx = math.max(b.left_top.x - x, 0, x - b.right_bottom.x)
  local dy = math.max(b.left_top.y - y, 0, y - b.right_bottom.y)
  return math.sqrt(dx * dx + dy * dy)
end

--- Event target if it is a valid enemy in range, otherwise the first enemy along the aim line.
local function find_target(source, event, range)
  local s = source.position
  local t = event.target_entity
  if is_target(source, t) and box_distance(t, s.x, s.y) <= range + 1 then return t end
  local tp = event.target_position
  if not tp then return nil end
  local dx, dy = tp.x - s.x, tp.y - s.y
  local len = math.sqrt(dx * dx + dy * dy)
  if len < 0.01 then return nil end
  dx, dy = dx / len, dy / len
  local forces, pvp = enemy_forces(source.force)
  for d = 0.5, range, 0.5 do
    local x, y = s.x + dx * d, s.y + dy * d
    local best, best_dist
    for _, e in ipairs(enemies_near(source, x, y, AIM_HALF, forces, pvp)) do
      local dist = box_distance(e, x, y)
      if not best or dist < best_dist then best, best_dist = e, dist end
    end
    if best then return best end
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
  -- Neighbours are collected before any damage: damage runs other mods' event handlers at once, and those may
  -- remove the shooter or any other entity.
  local splash = {}
  local r = mode == "disintegrate" and cfg("disintegrate-splash-radius") or 0
  if r > 0 then
    local forces, pvp = enemy_forces(force)
    for _, e in ipairs(enemies_near(source, pos.x, pos.y, r, forces, pvp)) do
      if e ~= target and box_distance(e, pos.x, pos.y) <= r then splash[#splash + 1] = e end
    end
  end
  local function damage(e, value)
    if not e.valid then return end
    local by = source.valid and source or nil
    e.damage(value, force, "laser", by, by)
  end
  damage(target, amount)
  for _, e in ipairs(splash) do damage(e, amount * 0.5) end
  if mode == "disintegrate" then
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
