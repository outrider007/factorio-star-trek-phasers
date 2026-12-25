-- Logic test of scripts/modes.lua firing (target finding, damage, stun, disintegrate) with fakes.
-- Usage: lua5.4 tools/mock_fire_test.lua
package.path = "./?.lua;" .. package.path
defines = { inventory = { character_guns = 1, character_ammo = 2 } }
local S = { ["type2-range"] = 20, ["type2-damage"] = 80, ["stun-damage-multiplier"] = 0.25,
  ["disintegrate-damage-multiplier"] = 2.5, ["disintegrate-splash-radius"] = 1.5,
  ["klingon"] = false, ["klingon-experimental"] = false }
settings = { startup = setmetatable({}, { __index = function(_, k) return { value = S[k:gsub("^fazery%-", "")] } end }) }
storage = {}
prototypes = { item = setmetatable({}, { __index = function(_, k) return { localised_name = { "item-name." .. k } } end }) }
local modes = dofile("scripts/modes.lua")

local created, sounds = {}, {}
local player_force = { name = "player", is_enemy = function(f) return f.name == "enemy" end,
  get_ammo_damage_modifier = function() return 0.5 end }
local enemy_force = { name = "enemy" }
local enemies = {}
local surface = {
  create_entity = function(t) created[#created + 1] = t; return t end,
  play_sound = function(t) sounds[#sounds + 1] = t.path end,
  find_entities_filtered = function(f)
    local out = {}
    for _, e in ipairs(enemies) do
      if e.valid then
        local px, py = f.position.x or f.position[1], f.position.y or f.position[2]
        local dx, dy = e.position.x - px, e.position.y - py
        if dx * dx + dy * dy <= f.radius ^ 2 then out[#out + 1] = e end
      end
    end
    return out
  end,
}
local function enemy(x, y, hp, typ)
  local e = { valid = true, position = { x = x, y = y }, force = enemy_force, is_entity_with_health = true,
              health = hp, type = typ or "unit", name = "biter", taken = 0 }
  function e.damage(a) e.taken = e.taken + a; e.health = e.health - a; if e.health <= 0 then e.valid = false end end
  enemies[#enemies + 1] = e
  return e
end
local guns = { { valid_for_read = true, name = "fazery-type2" } }
local char = { valid = true, type = "character", position = { x = 0, y = 0 }, force = player_force,
  surface = surface, selected_gun_index = 1, get_inventory = function() return guns end }
local player = { index = 1, character = char, create_local_flying_text = function() end,
  play_sound = function() end, print = function() end }
char.player = player
local function check(c, msg) if not c then error("FAIL: " .. msg, 2) end print("ok: " .. msg) end
local function fire(tp, te) created = {}; modes.fire({ source_entity = char, target_position = tp, target_entity = te }) end

-- kill mode (default): first enemy along the aim line takes 80 * 1.5 (research bonus)
local near, far = enemy(5, 0, 1000), enemy(10, 0, 1000)
fire({ x = 15, y = 0 })
check(near.taken == 120 and far.taken == 0, "kill: first enemy on the line takes 120")
check(created[1].name == "fazery-beam-kill" and created[1].target == near, "kill: beam goes to the hit enemy")
check(sounds[#sounds] == "fazery-phaser-kill", "kill: per-mode sound")
check(created[2].name == "fazery-impact-kill", "kill: impact effect")

-- out of range / no enemy: beam to clamped aim point, no damage
near.valid = false; far.valid = false
fire({ x = 0, y = 50 })
check(#created == 1 and created[1].target_position.y == 20, "miss: beam clamped to range 20")

-- stun: sticker + 0.25x
modes.cycle(player); modes.cycle(player); modes.cycle(player) -- kill -> disintegrate -> stun -> kill
modes.cycle(player); modes.cycle(player)                       -- -> disintegrate -> stun
local s1 = enemy(3, 3, 1000)
fire(nil, s1)
check(s1.taken == 30, "stun: 80 * 0.25 * 1.5 = 30 damage")
check(created[2].name == "fazery-stun-sticker" and created[2].target == s1, "stun: sticker applied")

-- disintegrate: 2.5x, splash 50% to neighbours, vaporise effect on kill
modes.cycle(player); modes.cycle(player) -- stun -> kill -> disintegrate
local d1, d2 = enemy(-6, 0, 100), enemy(-6, 1, 1000)
fire({ x = -10, y = 0 })
check(not d1.valid, "disintegrate: weak target destroyed (300 dmg)")
check(d2.taken == 150, "disintegrate: neighbour takes 50% splash")
local names = {}
for _, c in ipairs(created) do names[c.name] = true end
check(names["fazery-disintegrate-effect"], "disintegrate: vaporise effect spawned")
print("ALL PASSED")
