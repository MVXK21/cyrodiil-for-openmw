-- Places people and creatures once per cell as the player approaches. As in Morrowind, a kind of creature only appears from a certain level of the player on
-- (levels.lua); until then a weaker one takes its place, and creatures that were killed come back three days later, when the player returns. People do not.
-- State is kept in the save.
local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local core=require('openmw.core');local I=require('openmw.interfaces')
local spawns=require('scripts.cyrodiil.spawns');local levels=require('scripts.cyrodiil.levels');local FOES=require('scripts.cyrodiil.foes');local CITY=require('scripts.cyrodiil.cities').at
local done,made,died,timer,queue,near,look={},{},{},0,{},{},0 -- made: cell -> number in the cell's list -> creature. died: the same -> time
local RADIUS,PER_FRAME=2,4;local BACK=math.min(core.getGMST('fCorpseRespawnDelay') or 72,core.getGMST('fCorpseClearDelay') or 72)*3600
local function suffix(id) return tostring(id):match('%x+$'):sub(-6):lower() end
local function kindOf(id,l)
  l=levels[l];if not l then return id end
  local lv=types.Actor.stats.level(world.players[1]).current;if lv>=l[1] then return id end
  local c={};for _,e in ipairs(l[2]) do if e[1]<=lv then c[#c+1]=e[2] end end
  return #c>0 and c[math.random(#c)] or l[2][1][2]
end
-- Human enemies depend on the player's level as well (tools/foes.py). On the roads and in the woods they are at most three levels above the player; inside caves and ruins up to five, and now and
-- then a leader is stronger still. Once somebody stands there, they stay as they are.
local function foe(id,inside)
  local role=id:lower():match('^cyp_(%a+)_%d+$');local l=role and FOES[role];if not l then return end
  local want=types.Actor.stats.level(world.players[1]).current+(inside and math.random(-1,5)+(math.random(8)==1 and 4 or 0) or math.random(-2,3))
  local lv=l[1];for _,v in ipairs(l) do if v<=want then lv=v end end
  return ('CYP_%s_L%02d_%d'):format(role,lv,math.random(0,FOES.each-1))
end
local function entry(key,cell,wanted) -- queue everything of a cell, or only one number of its list
  local n=0;for id,x,y,z,yaw,kind,l in spawns[key]:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),([^,]+),(%a)(%d*)') do n=n+1
    if not wanted or n==wanted then queue[#queue+1]={id,tonumber(x),tonumber(y),tonumber(z),tonumber(yaw),kind,cell,key,n,tonumber(l)} end end
end
local function place(s,asleep)
  local ok,err=pcall(function()
    local o=world.createObject(s[6]=='n' and foe(s[1],not s[7].isExterior) or kindOf(s[1],s[10]),1);local water=s[6]=='w'
    o:teleport(s[7],util.vector3(s[2],s[3],s[4]+(water and 0 or 15)),{rotation=util.transform.rotateZ(s[5]),onGround=not water})
    if asleep and s[6]=='n' and o.recordId:find('^cyp_') and I.CyrodiilCrowd.near({x=s[2],y=s[3]}) then I.CyrodiilCrowd.put(o) end
    if s[6]~='n' then made[s[8]]=made[s[8]] or {};made[s[8]][s[9]]=o end
  end)
  if not ok then print('CYP spawn failed',s[1],err) end
end
local function gone(o) return not o:isValid() or o.count==0 or types.Actor.isDead(o) end
local function check(key,cell,entering)
  local l=made[key];if not l then return end;local now=world.getGameTime()
  for n,o in pairs(l) do local ok,g=pcall(gone,o)
    if ok and g then local d=died[key];if not d then d={};died[key]=d end
      if not d[n] then d[n]=now elseif entering and now-d[n]>=BACK then
        if o:isValid() and o.count>0 then o:remove() end;l[n]=nil;d[n]=nil;entry(key,cell,n) end end end
end
local function visit(key,cell,now,slow)
  if not spawns[key] then return end;now[key]=true
  if not done[key] then done[key]=true;entry(key,cell()) elseif not near[key] then check(key,cell(),true) elseif slow then check(key,cell(),false) end
end
-- Up to 0.6.1 the guards of Anvil stood on every post in Cyrodiil. In a save from then they are relieved when the player comes near: a soldier of that city takes the place.
local old=false
local function cityOf(a) -- the soldiers listed for this place or the nearest squares around it; nothing if they are still Anvil's
  local c=a.cell;if not c.isExterior then return (spawns[suffix(c.id)] or ''):match('CYP_guard_(%a+)_') end
  local ws=('000000'..suffix(c.worldSpaceId)):sub(-6);local gx,gy=math.floor(a.position.x/4096),math.floor(a.position.y/4096)
  for d=0,4 do for x=gx-d,gx+d do for y=gy-d,gy+d do if math.max(math.abs(x-gx),math.abs(y-gy))==d then
    local l=spawns[ws..':'..x..':'..y];if l then if l:find('PC_m1_Guard_',1,true) then return end;local h=l:match('CYP_guard_(%a+)_');if h then return h end end end end end end
end
local function relieve()
  for _,a in ipairs(world.activeActors) do local kind=a.recordId:match('^pc_m1_guard_(%a+_%a+)$')
    if kind and a.count>0 and not types.Actor.isDead(a) and tostring(a.cell.isExterior and a.cell.worldSpaceId or a.cell.id):find('FormId') then local h=cityOf(a);local id=h and ('CYP_guard_'..h..'_'..kind):lower()
      if h and not types.NPC.records[id] then for _,k in ipairs({'sc_ms','sc_fs','cha_mw','gst_ms','sc_mw'}) do local o=('cyp_guard_'..h..'_'..k):lower();if types.NPC.records[o] then id=o;break end end end
      if h and types.NPC.records[id] then world.createObject(id,1):teleport(a.cell,a.position,{rotation=a.rotation});a:remove() end end end
end
-- Up to 0.7.5 two fighters stood in the Arena, which is an empty venue now. Up to 0.6.3 Daedra and Dremora stood in the streets of Kvatch. In older saves they leave when the player comes near.
local function leave()
  for key,l in pairs(made) do if not spawns[key] then for n,o in pairs(l) do if o:isValid() then if o.count>0 and not types.Actor.isDead(o) then o:remove() end;l[n]=nil end end
    if not next(l) then made[key]=nil;died[key]=nil end end end
  for _,a in ipairs(world.activeActors) do if (a.recordId:find('^cyp_kvatchcastlewalldremora') or a.recordId:find('^cyp_arena%a+combatant')) and a.count>0 and not types.Actor.isDead(a) then a:remove() end end
end
-- Since 0.7.3 the mages wear robes. Whom an older save has placed already gets theirs when the player comes near.
local ROBES=require('scripts.cyrodiil.places').robes;local bare,robed=false,{}
local function dress()
  for _,a in ipairs(world.activeActors) do local r=ROBES[a.recordId]
    if r and not robed[a.id] and a.count>0 then robed[a.id]=true
      if not types.Actor.isDead(a) and types.Actor.inventory(a):countOf(r)==0 then world.createObject(r,1):moveInto(types.Actor.inventory(a));a:addScript('scripts/cyrodiil/robe.lua',{robe=r}) end end end
end
-- Up to 0.7.5 human enemies had fixed levels, most far too high. In older saves those who are still unhurt make way for others when the player arrives or is some way off.
local strong,seen=false,{}
local function refit(p,new)
  for _,a in ipairs(world.activeActors) do local id=foe(a.recordId,not a.cell.isExterior)
    if id and not seen[a.id] and a.count>0 and a.enabled then
      if types.Actor.isDead(a) then seen[a.id]=true
      elseif new or (a.position-p.position):length()>1800 then seen[a.id]=true;local h=types.Actor.stats.dynamic.health(a)
        if h.current>=h.base-.5 then world.createObject(id,1):teleport(a.cell,a.position,{rotation=a.rotation});a:remove() end end end end
end
-- When the player has come through a door or was teleported, everybody is placed at once, and arrival.lua keeps the screen black until they stand
local here,spot,asked,since=nil,nil,nil,0
local function arrived(p,c)
  local k=tostring(c.isExterior and c.worldSpaceId or c.id);local v=p.position;local new=k~=here or c.isExterior and (v-spot):length()>6000
  here,spot=k,v;return new
end
local function around(p,c,slow)
  local now={};if old and c then relieve() end;if strong and c then refit(p,since<40) end;if bare and c then dress() end
  if not c or not tostring(c.id):find('FormId') then near=now return end
  if not c.isExterior then visit(suffix(c.id),function() return c end,now,slow);near=now return end
  local ws=('000000'..suffix(c.worldSpaceId)):sub(-6);local gx,gy=math.floor(p.position.x/4096),math.floor(p.position.y/4096)
  for x=gx-RADIUS,gx+RADIUS do for y=gy-RADIUS,gy+RADIUS do local cell=function() return world.getExteriorCell(x,y,c) end
    visit(ws..':'..x..':'..y,cell,now,slow);if ws=='00003c' then for _,k in ipairs(CITY[x..':'..y] or {}) do visit(k,cell,now,slow) end end end end
  near=now
end
-- footing.lua found somebody with a floor through the body, or (under) with one overhead: then only who is listed right there at that height belongs up there
local function listed(a,z)
  local p=a.position;local gx,gy=math.floor(p.x/4096),math.floor(p.y/4096)
  for x=gx-1,gx+1 do for y=gy-1,gy+1 do local keys={'00003c:'..x..':'..y};for _,k in ipairs(CITY[x..':'..y] or {}) do keys[#keys+1]=k end
    for _,k in ipairs(keys) do for id,sx,sy,sz in (spawns[k] or ''):gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),[^;]+') do
      if id:lower()==a.recordId and (sx-p.x)^2+(sy-p.y)^2<500^2 and math.abs(sz-z)<40 then return true end end end end end
end
local function lift(d)
  local a=d.actor;if not a:isValid() or a.count==0 or not a.enabled then return end
  if d.under and not listed(a,a.position.z+d.rise) then return end
  a:teleport(a.cell,a.position+util.vector3(0,0,d.rise),{rotation=a.rotation})
end
local function onUpdate(dt)
  local p=world.players[1];local c=p and p.cell;local new=c and arrived(p,c);since=since+1
  timer=timer+dt;if new or timer>=.5 then timer=0;look=look+1;around(p,c,look%6==0) end
  if new then since=0 end;if new or since==2 or timer==0 and look%6==0 then leave() end
  for _=1,new and #queue or math.min(dt>.03 and 1 or PER_FRAME,#queue) do place(table.remove(queue),not new) end
  if asked and #queue==0 and since>=3 then asked:sendEvent('CypReady');asked=nil end -- what is placed now stands there from the next frame on
end
return{eventHandlers={CypArrived=function(p) asked=p end,CypLift=lift},engineHandlers={onUpdate=onUpdate,
  onSave=function() for _=1,#queue do place(table.remove(queue)) end;return{done=done,made=made,died=died,guards=not old,robes=not bare or nil,robed=robed,foes=not strong or nil,seen=seen} end,
  onLoad=function(d) d=d or {};here=nil;done,made,died=d.done or {},d.made or {},d.died or {};near={};bare=next(done)~=nil and not d.robes;robed=d.robed or {};strong=next(done)~=nil and not d.foes;seen=d.seen or {};since=0;old=next(done)~=nil and not d.guards end}}
