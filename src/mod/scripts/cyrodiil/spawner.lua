-- Spawns generated NPCs/creatures once per cell as the player approaches. State is kept in the save.
local world=require('openmw.world');local util=require('openmw.util')
local spawns=require('scripts.cyrodiil.spawns')
local done,timer,queue={},0,{}
local RADIUS,PER_FRAME=2,4
local function suffix(id) return tostring(id):match('%x+$'):sub(-6):lower() end
local function fill(key,cell)
  if done[key] or not spawns[key] then return end
  done[key]=true
  for id,x,y,z,yaw,kind in spawns[key]:gmatch('([^,;]+),([^,]+),([^,]+),([^,]+),([^,]+),(%a)') do
    queue[#queue+1]={id,tonumber(x),tonumber(y),tonumber(z),tonumber(yaw),kind,cell}
  end
end
local function place(s)
  local ok,err=pcall(function()
    local o=world.createObject(s[1],1);local water=s[6]=='w'
    o:teleport(s[7],util.vector3(s[2],s[3],s[4]+(water and 0 or 15)),{rotation=util.transform.rotateZ(s[5]),onGround=not water})
  end)
  if not ok then print('CYP spawn failed',s[1],err) end
end
local function onUpdate(dt)
  for _=1,math.min(PER_FRAME,#queue) do place(table.remove(queue)) end
  timer=timer+dt;if timer<0.5 then return end;timer=0
  local p=world.players[1];local c=p and p.cell;if not c or not tostring(c.id):find('FormId') then return end
  if not c.isExterior then fill(suffix(c.id),c) return end
  local ws='000000'..suffix(c.worldSpaceId);ws=ws:sub(-6)
  local gx,gy=math.floor(p.position.x/4096),math.floor(p.position.y/4096)
  for x=gx-RADIUS,gx+RADIUS do for y=gy-RADIUS,gy+RADIUS do
    local k=ws..':'..x..':'..y
    if spawns[k] and not done[k] then fill(k,world.getExteriorCell(x,y,c)) end
  end end
end
return{engineHandlers={onUpdate=onUpdate,
  onSave=function() for _=1,#queue do place(table.remove(queue)) end;return{done=done} end,
  onLoad=function(d) done=d and d.done or {} end}}
