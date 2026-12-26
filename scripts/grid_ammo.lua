-- Draws phaser ammo from the worn armor's equipment grid (battery equipment), so no extra module is needed.
-- Works with any armor that has an equipment grid (vanilla, Krastorio 2, Space Exploration suits).
-- Real "fazery-cell" ammo always has priority: cells from the inventory are loaded first, the grid charge is only
-- used when there are none. A charge lives only in a phaser's ammo slot; taken out, it goes back to the batteries.
local M = {}
local CHARGE, CELL = "fazery-grid-charge", "fazery-cell"
local GUNS = { ["fazery-type1"] = true, ["fazery-type2"] = true, ["fazery-type3"] = true }

local function cfg()
  local s = settings.startup
  return s["fazery-grid-ammo"].value,
         s["fazery-grid-shot-energy-kj"].value * 1000,
         math.floor(s["fazery-grid-charge-shots"].value)
end

--- Removes up to `amount` joules from battery equipment in the grid; returns what was drawn.
local function drain(grid, amount)
  local taken = 0
  for _, eq in pairs(grid.equipment) do
    if taken >= amount then break end
    if eq.valid and eq.type == "battery-equipment" and eq.energy > 0 then
      local d = math.min(eq.energy, amount - taken)
      eq.energy = eq.energy - d
      taken = taken + d
    end
  end
  return taken
end

--- Deletes a charge stack and returns its unused energy to the batteries (`grid` may be nil: just delete).
local function discard(grid, stack, shot_energy)
  local left = stack.ammo * shot_energy
  stack.clear()
  if not grid then return end
  for _, eq in pairs(grid.equipment) do
    if left <= 0 then break end
    if eq.valid and eq.type == "battery-equipment" then
      local d = math.min(eq.max_energy - eq.energy, left)
      if d > 0 then
        eq.energy = eq.energy + d
        left = left - d
      end
    end
  end
end

--- Removes charges that were taken out of the ammo slot (inventory, trash or cursor).
local function remove_strays(player, char, grid, shot_energy)
  local cursor = player.cursor_stack
  if cursor and cursor.valid_for_read and cursor.name == CHARGE then discard(grid, cursor, shot_energy) end
  for _, inv in pairs({ char.get_main_inventory(), char.get_inventory(defines.inventory.character_trash) }) do
    local stack = inv.find_item_stack(CHARGE)
    while stack do
      discard(grid, stack, shot_energy)
      stack = inv.find_item_stack(CHARGE)
    end
  end
end

--- First stack of phaser cells (any quality) in the main inventory, or nil.
local function find_cells(char)
  local inv = char.get_main_inventory()
  if not inv then return nil end
  for quality in pairs(prototypes.quality) do
    local stack = inv.find_item_stack({ name = CELL, quality = quality })
    if stack then return stack end
  end
  return nil
end

--- Fills one gun slot if it holds a phaser and its ammo slot is empty or a partial grid charge:
-- with cells from the inventory if there are any, otherwise from the grid.
local function fill_slot(char, grid, gun, slot, shot_energy, shots)
  if not (gun.valid_for_read and GUNS[gun.name]) then
    -- not a phaser: never leave a hidden grid charge in this slot
    if slot.valid_for_read and slot.name == CHARGE then discard(grid, slot, shot_energy) end
    return
  end
  if slot.valid_for_read and slot.name ~= CHARGE then return end -- a real cell is loaded: leave it alone
  local cells = find_cells(char)
  if cells then
    if slot.valid_for_read then discard(grid, slot, shot_energy) end
    slot.transfer_stack(cells)
    if slot.valid_for_read then return end
  end
  local current = slot.valid_for_read and slot.ammo or 0
  local want = shots - current
  if want <= 0 then return end

  local affordable = math.min(want, math.floor(grid.available_in_batteries / shot_energy))
  if affordable <= 0 then return end
  local got = math.floor(drain(grid, affordable * shot_energy) / shot_energy + 1e-6)
  if got <= 0 then return end

  if slot.valid_for_read then
    slot.ammo = current + got
  else
    slot.set_stack{ name = CHARGE, count = 1, ammo = got }
  end
end

--- Refill (or clean up) every gun slot of one player. Safe to call often.
-- All phaser slots are charged, not only the selected one: Factorio will not let you switch to
-- a gun without ammo, so the phaser must already be loaded before it can be selected.
function M.update(player)
  local enabled, shot_energy, shots = cfg()
  if not enabled then return end
  local char = player.character
  if not (char and char.valid) then return end
  local guns = char.get_inventory(defines.inventory.character_guns)
  local ammo = char.get_inventory(defines.inventory.character_ammo)
  if not (guns and ammo) then return end
  local grid = char.grid
  local has_grid = grid and grid.valid
  remove_strays(player, char, has_grid and grid or nil, shot_energy)

  for i = 1, math.min(#guns, #ammo) do
    if has_grid then
      fill_slot(char, grid, guns[i], ammo[i], shot_energy, shots)
    else
      -- armor removed: drop any leftover hidden charges
      local st = ammo[i]
      if st.valid_for_read and st.name == CHARGE then st.clear() end
    end
  end
end

return M
