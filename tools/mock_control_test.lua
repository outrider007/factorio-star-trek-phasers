-- Logic test of scripts/grid_ammo.lua with a fake player/grid. Usage: lua5.4 tools/mock_control_test.lua
package.path = "./?.lua;" .. package.path
defines = { inventory = { character_guns = 1, character_ammo = 2 } }
settings = { startup = { ["fazery-grid-ammo"] = { value = true }, ["fazery-grid-shot-energy-kj"] = { value = 300 },
  ["fazery-grid-charge-shots"] = { value = 5 } } }
local grid_ammo = dofile("scripts/grid_ammo.lua")

local function stack(name)
  local s = { valid = true, name = name, ammo = 0 }
  s.valid_for_read = name ~= nil
  function s.clear() s.name = nil; s.valid_for_read = false; s.ammo = 0 end
  function s.set_stack(d) s.name = d.name; s.ammo = d.ammo; s.valid_for_read = true end
  return s
end
local function make(gun, joules)
  local eqs = { { valid = true, type = "battery-equipment", energy = joules },
                { valid = true, type = "solar-panel-equipment", energy = 0 } }
  local grid = { valid = true, equipment = eqs }
  setmetatable(grid, { __index = function(_, k)
    if k == "available_in_batteries" then local t = 0 for _, e in ipairs(eqs) do if e.type == "battery-equipment" then t = t + e.energy end end return t end end })
  local guns, ammo = { stack(gun) }, { stack() }
  local char = { valid = true, selected_gun_index = 1, grid = grid,
    get_inventory = function(i) return i == 1 and guns or ammo end }
  guns.__len = nil; setmetatable(guns, { __len = function() return 1 end }); setmetatable(ammo, { __len = function() return 1 end })
  return { character = char }, ammo, eqs
end
local function check(c, msg) if not c then error("FAIL: " .. msg, 2) end print("ok: " .. msg) end

local p, ammo, eqs = make("fazery-type2", 5000000)
grid_ammo.update(p)
check(ammo[1].name == "fazery-grid-charge" and ammo[1].ammo == 5, "empty slot gets 5-shot charge")
check(math.abs(eqs[1].energy - (5000000 - 1500000)) < 1, "1.5 MJ drained from battery")
grid_ammo.update(p); check(ammo[1].ammo == 5, "full charge not refilled")
ammo[1].ammo = 2; grid_ammo.update(p); check(ammo[1].ammo == 5, "partial charge topped up")
local p2, a2 = make("fazery-type1", 200000); grid_ammo.update(p2)
check(not a2[1].valid_for_read, "not enough energy for one shot -> nothing")
local p3, a3 = make("fazery-type3", 5000000); a3[1].set_stack({ name = "fazery-cell", ammo = 20 }); grid_ammo.update(p3)
check(a3[1].name == "fazery-cell" and a3[1].ammo == 20, "real cell left untouched")
local p4, a4 = make("submachine-gun", 5000000); a4[1].set_stack({ name = "fazery-grid-charge", ammo = 3 }); grid_ammo.update(p4)
check(not a4[1].valid_for_read, "charge removed from a non-phaser slot")

-- phaser in slot 2 while slot 1 (SMG) is selected: phaser must still get charged so it can be selected
do
  local eqs = { { valid = true, type = "battery-equipment", energy = 5000000 } }
  local grid = setmetatable({ valid = true, equipment = eqs }, { __index = function(_, k)
    if k == "available_in_batteries" then return eqs[1].energy end end })
  local guns = setmetatable({ stack("submachine-gun"), stack("fazery-type2"), stack() }, { __len = function() return 3 end })
  local am = setmetatable({ stack("firearm-magazine"), stack(), stack() }, { __len = function() return 3 end })
  local char = { valid = true, selected_gun_index = 1, grid = grid, get_inventory = function(i) return i == 1 and guns or am end }
  grid_ammo.update({ character = char })
  check(am[2].name == "fazery-grid-charge" and am[2].ammo == 5, "unselected phaser slot is charged")
  check(am[1].name == "firearm-magazine" and not am[3].valid_for_read, "other slots untouched")
  char.grid = nil; grid_ammo.update({ character = char })
  check(not am[2].valid_for_read, "charge removed when armor (grid) is gone")
end
print("ALL PASSED")
