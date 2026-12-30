-- The districts of the Imperial City lie side by side with high walls between them. Nobody sees over those, but a few hundred people at once are more than a PC likes. So those of
-- other districts rest (disabled) until the player comes near a passage into theirs, sees them through one, or is high enough to look over the walls. Who is close by never rests.
local world=require('openmw.world');local types=require('openmw.types');local GATES=require('scripts.cyrodiil.cities').gates
local X,Y,PALACE,WALL,HIGH,LOW,CLOSE=28672,63424,4450,9500,4750,4100,1400 -- the middle of the city, how far the palace wall and the outer wall are from it, height from which one sees over them, and over those of the university and the prison
local NEAR,SIDE=750,300 -- from how far off a passage lets one into the next district; how far beside its middle a line of sight may pass, with room for people who walk and for the time until the next look
local ISLES={{'university',37952,47328,3300},{'prison',37440,78592,3300}}
local resting,timer,was={},0,nil
local function partAt(px,py)
  for _,i in ipairs(ISLES) do if (px-i[2])^2+(py-i[3])^2<i[4]^2 then return i[1] end end
  local x,y=px-X,py-Y;local r=math.sqrt(x*x+y*y);if r<PALACE then return 'palace' end;if r>WALL then return 'outside' end
  return math.floor((math.deg(math.atan2(y,x))+30)%360/60) -- six districts of equal size
end
local ends={};for i,g in ipairs(GATES) do -- which two parts a passage joins: well before each end, as some passages run askew
  local x,y=(g[1]+g[3])/2,(g[2]+g[4])/2;local d=math.sqrt((g[3]-g[1])^2+(g[4]-g[2])^2);local ux,uy=(g[3]-g[1])/d,(g[4]-g[2])/d
  ends[i]={x,y,partAt(g[1]-ux*900,g[2]-uy*900),partAt(g[3]+ux*900,g[4]+uy*900)} end
local function wake(o) if o:isValid() and o.count>0 then o.enabled=true end end
local function onUpdate(dt)
  timer=timer+dt;local p=world.players[1];local c=p and p.cell;if not c then return end
  local v=p.position;local mine -- nil: nobody rests
  if c.isExterior and tostring(c.worldSpaceId):find('FormId') then
    if v.z<HIGH and math.abs(v.x-X)<25000 and math.abs(v.y-Y)<25000 then mine=partAt(v.x,v.y) end
  else return end -- indoors nothing changes
  if mine==was and timer<.25 then return end;was,timer=mine,0
  local awake,through={},{} -- districts beyond a passage close by; passages one may look through
  if mine then awake[mine]=true;for _,g in ipairs(ends) do if g[3]==mine or g[4]==mine then through[#through+1]=g
    if (g[1]-v.x)^2+(g[2]-v.y)^2<NEAR^2 then awake[g[3]]=true;awake[g[4]]=true end end end end
  local function seen(o)
    local x,y=o.x-v.x,o.y-v.y;local l=x*x+y*y
    for _,g in ipairs(through) do local a,b=g[1]-v.x,g[2]-v.y;local t=(a*x+b*y)/l;if t>0 and t<1 and (a-t*x)^2+(b-t*y)^2<SIDE^2 then return true end end
  end
  local function hidden(o) local w=o.position;local q=partAt(w.x,w.y)
    return not awake[q] and q~='outside' and not (v.z>LOW and type(q)=='string' and q~='palace') and (w-v):length()>CLOSE and not seen(w) end
  for k,o in pairs(resting) do
    if not o:isValid() or not mine or not hidden(o) then wake(o);resting[k]=nil end end
  if not mine then return end
  for _,a in ipairs(world.activeActors) do
    if a.type==types.NPC and a.recordId:find('^cyp_') and a.enabled and hidden(a) then a.enabled=false;resting[a.id]=a end end
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,resting=resting} end,onLoad=function(d) resting=d and d.resting or {};was=nil end}}
