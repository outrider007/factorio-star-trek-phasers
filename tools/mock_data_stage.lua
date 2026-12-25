-- Runs the data stage with a minimal fake Factorio `data`/`settings` to catch Lua errors.
-- Usage: lua5.4 tools/mock_data_stage.lua [se]
package.path = "./?.lua;" .. package.path
function table.deepcopy(t) if type(t) ~= "table" then return t end local r = {} for k, v in pairs(t) do r[k] = table.deepcopy(v) end return r end

local raw = setmetatable({}, { __index = function(t, k) local v = {} rawset(t, k, v) return v end })
data = { raw = raw }
function data:extend(list) for _, p in ipairs(list) do assert(p.type and p.name, "prototype without type/name"); raw[p.type][p.name] = p end end
raw.beam["laser-beam"] = { type = "beam", name = "laser-beam", body = { { filename = "x.png" } }, start = { filename = "y.png" } }
raw.projectile["rocket"] = { type = "projectile", name = "rocket", animation = { filename = "r.png" }, action = {} }
raw.ammo["rocket"] = { type = "ammo", name = "rocket", ammo_category = "rocket",
  ammo_type = { action = { type = "direct", action_delivery = { type = "projectile", projectile = "rocket" } } } }
raw.gun["rocket-launcher"] = { type = "gun", name = "rocket-launcher", attack_parameters = { ammo_category = "rocket", cooldown = 60, range = 30 } }
raw.projectile["grenade"] = { type = "projectile", name = "grenade", animation = { filename = "g.png" }, action = {} }
raw.capsule["grenade"] = { type = "capsule", name = "grenade", capsule_action = { type = "throw", attack_parameters = { ammo_type = {
  action = { type = "direct", action_delivery = { type = "projectile", projectile = "grenade" } } } } } }
raw["electric-turret"]["laser-turret"] = { type = "electric-turret", name = "laser-turret", minable = { result = "laser-turret" },
  energy_source = { type = "electric", buffer_capacity = "801kJ", input_flow_limit = "9600kW" },
  attack_parameters = { range = 24, cooldown = 40, damage_modifier = 2, ammo_type = { energy_consumption = "800kJ", action = { type = "direct",
  action_delivery = { type = "beam", beam = "laser-beam", max_length = 24, duration = 40 } } } } }
raw.item["laser-turret"] = { type = "item", name = "laser-turret" }
raw.gun["submachine-gun"] = { attack_parameters = { sound = {} } }

-- load settings.lua defaults into settings.startup
local defs = {}
local real = data
data = { extend = function(_, list) for _, s in ipairs(list) do defs[s.name] = { value = s.default_value } end end }
dofile("settings.lua")
data = real
if os.getenv("KL") then defs["fazery-klingon"].value = true end
if os.getenv("KLX") then defs["fazery-klingon"].value = true; defs["fazery-klingon-experimental"].value = true end
settings = { startup = defs }

if arg[1] == "se" then mods = { ["space-exploration"] = "0.7" }; raw.tool["space-science-pack"] = { type = "tool", name = "space-science-pack" }; raw.technology["space-science-pack"] = { type = "technology", name = "space-science-pack", prerequisites = {}, unit = { ingredients = {} } } end

mods = mods or {}
dofile("data.lua"); dofile("data-final-fixes.lua")

-- every graphics/sound file referenced by a prototype must exist on disk
local missing = {}
local function scan(t, seen)
  if type(t) ~= "table" or seen[t] then return end
  seen[t] = true
  for k, v in pairs(t) do
    if (k == "filename" or k == "icon") and type(v) == "string" and v:find("^__star%-trek%-phasers__/") then
      local path = v:gsub("^__star%-trek%-phasers__/", "")
      local f = io.open(path, "rb")
      if f then f:close() else missing[path] = true end
    elseif type(v) == "table" then scan(v, seen) end
  end
end
scan(raw, {})
for p in pairs(missing) do print("MISSING FILE: " .. p) end

local n = 0
for _, t in pairs(raw) do for _ in pairs(t) do n = n + 1 end end
print("OK, prototypes:", n)
for _, name in ipairs({ "fazery-phasers", "fazery-compression-phasers", "fazery-photon-weapons" }) do
  local u = raw.technology[name].unit.ingredients[1]
  print(name, u[1], "prereq:", table.concat(raw.technology[name].prerequisites, ","))
end

-- dump "type<TAB>name" of every fazery prototype for tools/check_locale.py
if os.getenv("DUMP_PROTOS") then
  for t, list in pairs(raw) do
    for n, p in pairs(list) do
      if tostring(n):find("^fazery") or (p.name and tostring(p.name):find("^fazery")) then
        print("PROTO\t" .. t .. "\t" .. n .. "\t" .. tostring(p.hidden or false) .. "\t" .. tostring(p.localised_name ~= nil))
      end
    end
  end
  for n, s in pairs(settings.startup) do print("SETTING\t" .. n) end
end

if os.getenv("KL") or os.getenv("KLX") then
  for _, e in ipairs(require("config.klingon")) do
    local pr = raw[e[1]][e[2]]
    local ln = pr and pr.localised_name
    local txt = "NOT SET"
    if ln then
      local parts = {}
      for i = 2, #ln do parts[#parts + 1] = type(ln[i]) == "table" and ("{" .. ln[i][1] .. "}") or ln[i] end
      txt = table.concat(parts)
    end
    print("KLINGON", e[1], e[2], txt)
  end
end
