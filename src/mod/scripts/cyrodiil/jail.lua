-- Jail in Cyrodiil. The game only knows the prisons of Morrowind: it would send the player to one of them, and the stolen goods into its chest. Whoever is arrested in Cyrodiil comes out of the
-- Imperial City's prison instead, some days later, and the goods lie in the chest called Evidence inside. jail_player.lua watches the conversation. Crimes in Morrowind stay as they are.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types');local I=require('openmw.interfaces')
local V=util.vector3;local DAYS=3 -- at least. The game counts one day per 100 gold of bounty
local OUT={pos=V(37098,78023,3188),yaw=-2.66} -- Oblivion's own spot for this, before the door and facing away from it; exact height, see travel.lua
local BESIDE={V(70,-40,0),V(-70,-40,0),V(70,-120,0),V(-70,-120,0),V(0,-160,0)}
local CHEST={cell=0x02c17c,id='08526f'} -- The Bastion, entrance hall
local PRISONS={'Buckmoth Legion Fort, Prison','Seyda Neen, Census and Excise Office','Moonmoth Legion Fort, Prison Towers','Pelagiad, South Wall','Ebonheart, Hawkmoth Legion Garrison',"Sadrith Mora, Wolverine Hall: Fighter's Guild",
 'Fort Frostmoth, Prison','Charach, Guardhouse','Goldstone, Dungeons'}
local GOLD='gold_001'
-- What the player has stolen: record -> how many. Scripts cannot read the game's own list, and in Cyrodiil's rooms, where it finds no prison, the game takes nothing away
local stolen={};local followers={};local watched={};local escort,pause=0,0
local function add(ids) for id,n in pairs(ids) do if id~=GOLD then stolen[id]=(stolen[id] or 0)+n end end end
local function owned(o,p)
  local w=o.owner;if w.recordId then return true end;if not w.factionId then return false end
  local r=types.NPC.getFactionRank(p,w.factionId) or 0;return r==0 or r<(w.factionRank or 0)
end
for _,t in ipairs({'Miscellaneous','Ingredient','Potion','Armor','Weapon','Clothing','Apparatus','Light','Lockpick','Probe','Repair'}) do -- books are only opened by this: objects.lua tells of them
  I.Activation.addHandlerForType(types[t],function(o,p) if p.type==types.Player and o.count>0 and o.recordId~=GOLD and owned(o,p) and not watched[o.id] then
    local bag=types.Actor.inventory(p);watched[o.id]={o=o,id=o.recordId,n=o.count,had=bag:countOf(o.recordId),gold=bag:countOf(GOLD),p=p,t=0} end end) end
-- Other mods may still prevent it, make it wait for an animation, or sell the thing instead. So it only counts once it is in the bag and nothing was paid
local function watch(dt)
  for k,w in pairs(watched) do w.t=w.t+dt
    if not w.o:isValid() or w.o.count==0 or w.o.parentContainer==w.p then watched[k]=nil
      local bag=types.Actor.inventory(w.p);if bag:countOf(w.id)>w.had and bag:countOf(GOLD)>=w.gold then add({[w.id]=w.n}) end
    elseif w.t>4 then watched[k]=nil end end
end
-- up to n of a kind from one place into another; returns how many are still missing
local function move(from,id,n,to)
  for _,i in ipairs(from:findAll(id)) do if n<=0 then break end;local m=math.min(n,i.count);if m>0 then (m<i.count and i:split(m) or i):moveInto(to);n=n-m end end
  return n
end
local function seize(d) -- d.missing: what the game itself has just taken away
  local p,bag=d.player,types.Actor.inventory(d.player);local all={}
  if next(d.missing) then all=d.missing else for id,n in pairs(stolen) do local m=math.min(n,bag:countOf(id));if m>0 then all[id]=m end end end
  stolen={};if not next(all) then return end
  local box=I.CyrodiilObjects.box(CHEST.cell,CHEST.id,p);if not box then print('CYP the Evidence chest is not there') return end;local to=types.Container.content(box)
  if not next(d.missing) then for id,n in pairs(all) do move(bag,id,n,to) end return end
  local left={};for id,n in pairs(all) do left[id]=n end
  for _,name in ipairs(PRISONS) do if not next(left) then break end
    local ok,cell=pcall(world.getCellByName,name);if ok and cell then for _,c in ipairs(cell:getAll(types.Container)) do if c.recordId=='stolen_goods' then
      for id,n in pairs(left) do n=move(types.Container.content(c),id,n,to);left[id]=n>0 and n or nil end end end end end
  for id,n in pairs(left) do local ok,o=pcall(world.createObject,id,n);if ok then o:moveInto(to) end end -- in the prison of another mod
end
local function jailed(p) followers={};escort=0;for _,a in ipairs(world.activeActors) do if a~=p then a:sendEvent('CypFollowing',p) end end end
local function here() return world.getExteriorCell(math.floor(OUT.pos.x/4096),math.floor(OUT.pos.y/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))) end
-- also some seconds later: mods that let followers keep up with the player may just have taken them to the prison in Morrowind
local function bring(all)
  local cell,turn=here(),util.transform.rotateZ(OUT.yaw)
  for n,a in ipairs(followers) do if a:isValid() and a.count>0 and not types.Actor.isDead(a) and (all or not a.cell or not a.cell.isExterior or a.cell.worldSpaceId~=cell.worldSpaceId or (a.position-OUT.pos):length()>3000) then
    a:teleport(cell,OUT.pos+turn*BESIDE[(n-1)%#BESIDE+1],{rotation=turn}) end end
end
local function onUpdate(dt)
  if next(watched) then watch(dt) end
  if escort>0 then escort=escort-dt;pause=pause+dt;if pause>.7 then pause=0;bring() end;if escort<=0 then followers={} end end
end
local function released(d)
  local p=d.player
  local r=p.cell.isExterior and not tostring(p.cell.worldSpaceId):find('FormId') and p.cell.region;if r and r~='' then core.sendGlobalEvent('CypRegion',r) end -- for weather.lua, which sees nothing while a window is open
  p:teleport(here(),OUT.pos,{rotation=util.transform.rotateZ(OUT.yaw)});bring(true);escort,pause=5,0
  local more=DAYS*24-(world.getGameTime()-d.since)/3600;if more>1 then world.advanceTime(more);p:sendEvent('CypDaysPassed') end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,stolen=stolen} end,onLoad=function(d) stolen=d and d.stolen or {};followers={};watched={};escort=0 end},
 eventHandlers={CypStole=add,CypSeize=seize,CypJailed=jailed,CypReleased=released,CypFollower=function(a) if escort<=0 then followers[#followers+1]=a end end}}
