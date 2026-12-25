std = "lua52c"
globals = { "data", "prototypes", "settings", "script", "defines", "storage", "game", "serpent", "log" }
max_line_length = 120
read_globals = { table = { fields = { "deepcopy" } } }
files["tools/"] = { std = "lua54", ignore = { "." } }
read_globals = { "mods", table = { fields = { "deepcopy" } } }
max_line_length = 140
files["config/"] = { max_line_length = false }
