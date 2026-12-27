-- Test mod for tools/real_test.sh: exercises every weapon through the real game API (no client needed).
local modes=require("modes_t")
local ga=require("__star-trek-phasers__/scripts/grid_ammo")
local function say(n,ok,x) log("TEST "..(ok and "PASS " or "FAIL ")..n.." "..tostring(x or "")) end
local function try(n,f) local ok,e=pcall(f) if not ok then say(n,false,e) end end
local s
local function fakeplayer(char,cursor) return {index=1,character=char,valid=true,cursor_stack=cursor,
  create_local_flying_text=function()end,play_sound=function()end,print=function(m) log("MSG "..serpent.line(m)) end} end
script.on_init(function()
  modes.init()
  s=game.surfaces[1]; s.request_to_generate_chunks({0,0},3); s.force_generate_chunk_requests()
  for _,e in pairs(s.find_entities_filtered{area={{-60,-60},{60,60}}}) do if e.valid and e.type~="character" then e.destroy() end end
  local t={} for x=-60,60 do for y=-60,60 do t[#t+1]={name="grass-1",position={x,y}} end end s.set_tiles(t)
  local pf=game.forces.player
  try("tech",function() for _,n in pairs{"fazery-phasers","fazery-compression-phasers","fazery-photon-weapons"} do pf.technologies[n].researched=true end
    local ok=true for _,n in pairs{"fazery-cell","fazery-type1","fazery-type2","fazery-type3","fazery-overload-grenade","fazery-torpedo-launcher","fazery-torpedo","fazery-tower"} do if not pf.recipes[n].enabled then ok=false end end say("recipes enabled",ok) end)
  if script.active_mods["space-exploration"] then for _,n in pairs{"fazery-phasers","fazery-compression-phasers","fazery-photon-weapons"} do
    local i=prototypes.technology[n].research_unit_ingredients; say("SE science "..n,#i==1 and i[1].name=="space-science-pack",i[1].name) end end
  local c=s.create_entity{name="character",position={0,0},force=pf}
  local arm=c.get_inventory(defines.inventory.character_armor); arm.insert("power-armor-mk2")
  local b=c.grid.put{name="battery-equipment"}; b.energy=b.max_energy
  local guns,ammo=c.get_inventory(defines.inventory.character_guns),c.get_inventory(defines.inventory.character_ammo)
  guns[1].set_stack("fazery-type2")
  local scr=game.create_inventory(1); local p=fakeplayer(c,scr[1])
  try("grid",function() local e0=b.energy; ga.update(p)
    say("grid charge loaded",ammo[1].valid_for_read and ammo[1].name=="fazery-grid-charge",ammo[1].valid_for_read and ammo[1].ammo); say("battery drained",b.energy<e0)
    c.insert{name="fazery-cell",count=5}; ga.update(p); say("cells take priority",ammo[1].name=="fazery-cell",ammo[1].count); say("energy returned",math.abs(b.energy-e0)<1,b.energy)
    scr[1].set_stack{name="fazery-grid-charge",count=1,ammo=1}; ga.update(p); say("stray removed",not scr[1].valid_for_read) end)
  try("mode",function() c.selected_gun_index=1; local a=modes.get_mode(p,"fazery_type2"); modes.cycle(p); say("cycle",modes.get_mode(p,"fazery_type2")~=a,modes.get_mode(p,"fazery_type2")) end)
  -- real entity API behind a thin proxy that only adds .player
  local src
  REAL=c
  local surf=setmetatable({},{__index=function(_,k) if k=="create_entity" then return function(a) if a.source==src then a.source=c end return s.create_entity(a) end end return s[k] end})
  src=setmetatable({},{__index=function(_,k) if k=="player" then return p elseif k=="surface" then return surf end return c[k] end})
  local dm=pf.get_ammo_damage_modifier("laser"); say("laser modifier",dm~=nil,dm)
  for _,m in pairs{"stun","kill","disintegrate"} do try("fire "..m,function()
    storage.fazery_modes[1].fazery_type2=m
    local n=s.create_entity{name="behemoth-biter",position={8,0},force="enemy"}; local h=n.health
    local near=s.create_entity{name="behemoth-biter",position={9.5,1},force="enemy"}; local h2=near.health
    -- damage() refuses the proxy as dealer, so report through a wrapper-free source check
    local ok,e=pcall(modes.fire,{source_entity=src,target_position={x=8,y=0}})
    log("fire "..m.." -> "..tostring(ok).." "..tostring(e)); say("fire "..m,ok and (not n.valid or n.health<h),n.valid and n.health-h or "dead")
    if near.valid then log("splash "..(near.health-h2)) near.destroy() end
    if n.valid then n.destroy() end end) end
  -- weapons that run entirely in the engine
  try("torpedo",function() local n=s.create_entity{name="biter-spawner",position={30,30},force="enemy"}
    s.create_entity{name="fazery-torpedo-projectile",position={20,30},target=n,speed=0.5,force=pf}; storage.n=n; storage.nh=n.health end)
  try("grenade",function() local n=s.create_entity{name="biter-spawner",position={-30,30},force="enemy"}
    s.create_entity{name="fazery-overload-grenade-projectile",position={-20,30},target=n.position,speed=0.4,force=pf}; storage.g=n; storage.gh=n.health end)
  try("tower",function() local tw=s.create_entity{name="fazery-tower",position={0,-40},force=pf}; tw.energy=1e9
    local n=s.create_entity{name="biter-spawner",position={12,-40},force="enemy"}; storage.w=n; storage.wh=n.health; storage.t=tw end)
  -- real gun shot by an engine-driven character: script trigger event must arrive
  try("shoot",function() local d=s.create_entity{name="character",position={-40,-40},force=pf}
    d.get_inventory(defines.inventory.character_guns)[1].set_stack("fazery-type3"); d.get_inventory(defines.inventory.character_ammo)[1].set_stack{name="fazery-cell",count=10}
    storage.d=d; storage.ammo0=d.get_inventory(defines.inventory.character_ammo)[1].ammo; storage.dw=s.create_entity{name="biter-spawner",position={-28,-40},force="enemy"} end)
end)
script.on_event(defines.events.on_script_trigger_effect,function(e) if e.effect_id=="fazery-fire" then storage.ev=(storage.ev or 0)+1; storage.evp=e.source_entity and e.source_entity.type end end)
script.on_event(defines.events.on_tick,function(e)
  if storage.d and storage.d.valid then storage.d.shooting_state={state=defines.shooting.shooting_enemies,position={-28,-40}} end
  if storage.t and storage.t.valid then storage.t.energy=1e9 end
  if e.tick==300 then
    local function hurt(n,x,h) say(n,not x.valid or x.health<h,x.valid and x.health-h or "dead") end
    hurt("torpedo hit",storage.n,storage.nh); hurt("grenade hit",storage.g,storage.gh); hurt("tower hit",storage.w,storage.wh)
    say("gun fires script event",(storage.ev or 0)>0,tostring(storage.ev).." "..tostring(storage.evp)); log("TEST END") end
end)
