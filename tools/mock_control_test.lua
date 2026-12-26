-- Logic test of scripts/grid_ammo.lua with a fake player/grid. Usage: lua5.4 tools/mock_control_test.lua
package.path = "./?.lua;" .. package.path
defines = { inventory = { character_guns = 1, character_ammo = 2, character_trash = 3 } }
prototypes = { quality = { normal = {}, legendary = {} } }
settings = { startup = { ["fazery-grid-ammo"] = { value = true }, ["fazery-grid-shot-energy-kj"] = { value = 300 },
  ["fazery-grid-charge-shots"] = { value = 5 } } }
local grid_ammo = dofile("scripts/grid_ammo.lua")

local function stack(name)
  local s = { valid = true, name = name, ammo = 0, count = 1, quality = "normal" }
  s.valid_for_read = name ~= nil
  function s.clear() s.name = nil; s.valid_for_read = false; s.ammo = 0 end
  function s.set_stack(d) s.name = d.name; s.ammo = d.ammo; s.count = d.count or 1; s.valid_for_read = true end
  function s.transfer_stack(o)
    assert(not s.valid_for_read, "slot must be empty")
    s.name, s.ammo, s.count, s.quality, s.valid_for_read = o.name, o.ammo, o.count, o.quality, true
    o.clear()
    return true
  end
  return s
end
-- Inventory with `find_item_stack` as in the API: a plain name only finds normal quality.
local function inventory(...)
  local inv = { ... }
  function inv.find_item_stack(id)
    local name, quality = id, "normal"
    if type(id) == "table" then name, quality = id.name, id.quality end
    for _, s in ipairs(inv) do
      if s.valid_for_read and s.name == name and s.quality == quality then return s end
    end
  end
  return inv
end
local function make(gun, joules)
  local eqs = { { valid = true, type = "battery-equipment", energy = joules, max_energy = 5000000 },
                { valid = true, type = "solar-panel-equipment", energy = 0 } }
  local grid = { valid = true, equipment = eqs }
  setmetatable(grid, { __index = function(_, k)
    if k == "available_in_batteries" then local t = 0 for _, e in ipairs(eqs) do if e.type == "battery-equipment" then t = t + e.energy end end return t end end })
  local guns, ammo = { stack(gun) }, { stack() }
  local char = { valid = true, selected_gun_index = 1, grid = grid,
    main = inventory(), trash = inventory() }
  function char.get_inventory(i) return i == 1 and guns or i == 2 and ammo or char.trash end
  function char.get_main_inventory() return char.main end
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
  local eqs = { { valid = true, type = "battery-equipment", energy = 5000000, max_energy = 5000000 } }
  local grid = setmetatable({ valid = true, equipment = eqs }, { __index = function(_, k)
    if k == "available_in_batteries" then return eqs[1].energy end end })
  local guns = setmetatable({ stack("submachine-gun"), stack("fazery-type2"), stack() }, { __len = function() return 3 end })
  local am = setmetatable({ stack("firearm-magazine"), stack(), stack() }, { __len = function() return 3 end })
  local char = { valid = true, selected_gun_index = 1, grid = grid, get_main_inventory = function() return inventory() end,
    get_inventory = function(i) return i == 1 and guns or i == 2 and am or inventory() end }
  grid_ammo.update({ character = char })
  check(am[2].name == "fazery-grid-charge" and am[2].ammo == 5, "unselected phaser slot is charged")
  check(am[1].name == "firearm-magazine" and not am[3].valid_for_read, "other slots untouched")
  char.grid = nil; grid_ammo.update({ character = char })
  check(not am[2].valid_for_read, "charge removed when armor (grid) is gone")
end

-- cells in the inventory go first and replace a charge, whose energy returns to the battery
do
  local q, a, e = make("fazery-type2", 5000000)
  grid_ammo.update(q)
  local cells = stack("fazery-cell"); cells.ammo = 20; cells.count = 50; cells.quality = "legendary"
  q.character.main = inventory(cells)
  grid_ammo.update(q)
  check(a[1].name == "fazery-cell" and a[1].count == 50 and not cells.valid_for_read, "cells replace the grid charge")
  check(a[1].quality == "legendary", "cells of any quality are found")
  check(math.abs(e[1].energy - 5000000) < 1, "energy of the replaced charge is returned")
end
-- charges taken out of the slot disappear from inventory, trash and cursor, without losing or creating energy
do
  local q, a, e = make("fazery-type2", 5000000)
  grid_ammo.update(q)
  local function stray(n) local s = stack("fazery-grid-charge"); s.ammo = n; return s end
  q.character.main = inventory(stray(1), stray(1)); q.character.trash = inventory(stray(1)); q.cursor_stack = stray(2)
  a[1].clear()
  grid_ammo.update(q)
  check(not q.character.main[1].valid_for_read and not q.character.main[2].valid_for_read
    and not q.character.trash[1].valid_for_read and not q.cursor_stack.valid_for_read, "stray charges removed")
  check(a[1].ammo == 5 and math.abs(e[1].energy - 3500000) < 1, "stray charges: energy balance unchanged")
  q.character.grid = nil; q.cursor_stack = stray(5)
  grid_ammo.update(q)
  check(not q.cursor_stack.valid_for_read and not a[1].valid_for_read, "no armor: stray charges just disappear")
end
print("ALL PASSED")
