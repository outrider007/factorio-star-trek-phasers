-- Draws phaser ammo from the worn armor's equipment grid (battery equipment), so no extra module is needed.
-- Works with any armor that has an equipment grid (vanilla, Krastorio 2, Space Exploration suits).
-- Real "fazery-cell" ammo always has priority: the grid charge is only placed in an EMPTY ammo slot.
local M = {}
local CHARGE = "fazery-grid-charge"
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

--- Fills one gun slot from the grid if it holds a phaser and its ammo slot is empty or a partial grid charge.
local function fill_slot(grid, gun, slot, shot_energy, shots)
  if not (gun.valid_for_read and GUNS[gun.name]) then
    -- not a phaser: never leave a hidden grid charge in this slot
    if slot.valid_for_read and slot.name == CHARGE then slot.clear() end
    return
  end
  local current = 0
  if slot.valid_for_read then
    if slot.name ~= CHARGE then return end -- a real cell is loaded: leave it alone
    current = slot.ammo
  end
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

  for i = 1, math.min(#guns, #ammo) do
    if has_grid then
      fill_slot(grid, guns[i], ammo[i], shot_energy, shots)
    else
      -- armor removed: drop any leftover hidden charges
      local st = ammo[i]
      if st.valid_for_read and st.name == CHARGE then st.clear() end
    end
  end
end

return M
