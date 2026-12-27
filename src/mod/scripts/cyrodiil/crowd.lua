-- The districts of the Imperial City lie side by side with high walls between them. Nobody sees over those, but a few hundred people at once are more than a PC likes. So those of
-- other districts rest (disabled) until the player comes into theirs, or high enough to look over the walls. Who is close by never rests, whatever the walls say.
local world=require('openmw.world');local types=require('openmw.types')
local X,Y,PALACE,WALL,HIGH,LOW,CLOSE=28672,63424,4450,9500,4750,4100,1600 -- the middle of the city, how far the palace wall and the outer wall are from it, height from which one sees over them, and over those of the university and the prison
local ISLES={{'university',37952,47328,3300},{'prison',37440,78592,3300}}
local resting,timer,was={},0,nil
local function part(p)
  for _,i in ipairs(ISLES) do if (p.x-i[2])^2+(p.y-i[3])^2<i[4]^2 then return i[1] end end
  local x,y=p.x-X,p.y-Y;local r=math.sqrt(x*x+y*y);if r<PALACE then return 'palace' end;if r>WALL then return 'outside' end
  return math.floor((math.deg(math.atan2(y,x))+30)%360/60) -- six districts of equal size
end
local function wake(o) if o:isValid() and o.count>0 then o.enabled=true end end
local function onUpdate(dt)
  timer=timer+dt;local p=world.players[1];local c=p and p.cell;if not c then return end
  local v=p.position;local mine -- nil: nobody rests
  if c.isExterior and tostring(c.worldSpaceId):find('FormId') then
    if v.z<HIGH and math.abs(v.x-X)<25000 and math.abs(v.y-Y)<25000 then mine=part(v) end
  else return end -- indoors nothing changes
  local function hidden(o) local q=part(o.position);return q~=mine and q~='outside' and not (v.z>LOW and type(q)=='string' and q~='palace') and (o.position-v):length()>CLOSE end
  if mine==was and timer<.5 then return end;was,timer=mine,0
  for k,o in pairs(resting) do
    if not o:isValid() or not mine or not hidden(o) then wake(o);resting[k]=nil end end
  if not mine then return end
  for _,a in ipairs(world.activeActors) do
    if a.type==types.NPC and a.recordId:find('^cyp_') and a.enabled and hidden(a) then a.enabled=false;resting[a.id]=a end end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,resting=resting} end,onLoad=function(d) resting=d and d.resting or {};was=nil end}}
