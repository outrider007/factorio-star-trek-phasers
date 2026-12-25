local modes = require("scripts.modes")
local grid_ammo = require("scripts.grid_ammo")

script.on_init(modes.init)
script.on_configuration_changed(modes.init)

script.on_event("fazery-cycle-mode", function(e)
  local player = game.get_player(e.player_index)
  if player then modes.cycle(player) end
end)

script.on_event(defines.events.on_script_trigger_effect, function(e)
  if e.effect_id == "fazery-fire" then modes.fire(e) end
end)

-- Refill phaser ammo from the armor grid a few times per second (deterministic, multiplayer-safe).
script.on_nth_tick(5, function()
  for _, player in pairs(game.connected_players) do grid_ammo.update(player) end
end)
