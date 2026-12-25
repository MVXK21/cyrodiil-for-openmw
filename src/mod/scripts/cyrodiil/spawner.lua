-- Places people and creatures once per cell as the player approaches. As in Morrowind, a kind of creature only appears from a certain level of the player on
-- (levels.lua); until then a weaker one takes its place, and creatures that were killed come back three days later, when the player returns. People do not.
-- State is kept in the save.
local world=require('openmw.world');local util=require('openmw.util');local types=require('openmw.types');local core=require('openmw.core')
local spawns=require('scripts.cyrodiil.spawns');local levels=require('scripts.cyrodiil.levels')
local done,made,died,timer,queue,near,look={},{},{},0,{},{},0 -- made: cell -> number in the cell's list -> creature. died: the same -> time
local RADIUS,PER_FRAME=2,4;local BACK=math.min(core.getGMST('fCorpseRespawnDelay') or 72,core.getGMST('fCorpseClearDelay') or 72)*3600
local function suffix(id) return tostring(id):match('%x+$'):sub(-6):lower() end
local function kindOf(id,l)
  l=levels[l];if not l then return id end
  local lv=types.Actor.stats.level(world.players[1]).current;if lv>=l[1] then return id end
  local c={};for _,e in ipairs(l[2]) do if e[1]<=lv then c[#c+1]=e[2] end end
  return #c>0 and c[math.random(#c)] or l[2][1][2]
end
local function entry(key,cell,wanted) -- queue everything of a cell, or only one number of its list
  local n=0;for id,x,y,z,yaw,kind,l in spawns[key]:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),([^,]+),(%a)(%d*)') do n=n+1
    if not wanted or n==wanted then queue[#queue+1]={id,tonumber(x),tonumber(y),tonumber(z),tonumber(yaw),kind,cell,key,n,tonumber(l)} end end
end
local function place(s)
  local ok,err=pcall(function()
    local o=world.createObject(kindOf(s[1],s[10]),1);local water=s[6]=='w'
    o:teleport(s[7],util.vector3(s[2],s[3],s[4]+(water and 0 or 15)),{rotation=util.transform.rotateZ(s[5]),onGround=not water})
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
local function onUpdate(dt)
  for _=1,math.min(PER_FRAME,#queue) do place(table.remove(queue)) end
  timer=timer+dt;if timer<0.5 then return end;timer=0;look=look+1;local slow=look%6==0
  local p=world.players[1];local c=p and p.cell;local now={};if not c or not tostring(c.id):find('FormId') then near=now return end
  if not c.isExterior then visit(suffix(c.id),function() return c end,now,slow);near=now return end
  local ws=('000000'..suffix(c.worldSpaceId)):sub(-6);local gx,gy=math.floor(p.position.x/4096),math.floor(p.position.y/4096)
  for x=gx-RADIUS,gx+RADIUS do for y=gy-RADIUS,gy+RADIUS do visit(ws..':'..x..':'..y,function() return world.getExteriorCell(x,y,c) end,now,slow) end end
  near=now
end
return{engineHandlers={onUpdate=onUpdate,
  onSave=function() for _=1,#queue do place(table.remove(queue)) end;return{done=done,made=made,died=died} end,
  onLoad=function(d) d=d or {};done,made,died=d.done or {},d.made or {},d.died or {};near={} end}}
