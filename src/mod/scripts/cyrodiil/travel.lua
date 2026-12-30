-- Ships between Ebonheart and the Waterfront of the Imperial City. The captain stands at both ends (two records, one man) and offers the journey in the usual travel window. That window can only reach
-- places in Morrowind's format, so the way to Cyrodiil leads through an empty cell called "Imperial City Waterfront", which nobody gets to see: from there
-- the player and those who follow are taken on at once.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local P=require('scripts.cyrodiil.places');local V=util.vector3;local STOP='imperial city waterfront';local timer,waited,done,rest=0,0,{},0
local WAIT=.45 -- seconds. OpenMW tidies up once a second, starting right after a cell has loaded, and may crash if a new land is opened in the same moment
-- Exact heights, not onGround: for a land that is only just loading, OpenMW takes the bare earth for the ground, and that lies under the paving here
local HERE={pos=V(18920,47980,277),yaw=-.93} -- where the ship lands: the round plaza, looking at the captain and the ships
local BESIDE={V(40,-80,0),V(-40,-80,0),V(80,-40,0),V(0,-120,0),V(40,-160,0),V(-40,-160,0)} -- followers; all measured to be free of trees and walls
local CAPTAIN={id='cyp_captain_waterfront',pos=V(18760,48100,319),yaw=2.21} -- on the rim, by the way down to the jetty
local last
local move -- a save from before 0.6.2 has the captain on the slope outside the wall
local settled -- a save from before 0.7.3 may have the captain at Ebonheart standing in somebody
local DOCK=V(20426,-101409,163) -- Ebonheart
local function water(p) return world.getExteriorCell(math.floor(p.x/4096),math.floor(p.y/4096),world.getCellById(core.getFormId('CyrodiilWorld.esm',0x023777))) end
local function put(id,cell,pos,yaw) world.createObject(id,1):teleport(cell,pos,{rotation=util.transform.rotateZ(yaw),onGround=true}) end
local function near(a,b,r) return math.abs(a.x-b.x)<r and math.abs(a.y-b.y)<r end
local function dock() -- where Morrowind's own ships land. Mods that rebuild the town move that spot, and our captain with it
  for _,id in ipairs({'vevrana aryon','baleni salavel'}) do local r=types.NPC.records[id]
    if r then for _,t in ipairs(r.travelDestinations) do if near(t.position,DOCK,6000) then return t.position end end end end
  return DOCK
end
local function onUpdate(dt)
  local p=world.players[1];local c=p and p.cell;if not c then return end
  if tostring(c.id):lower()==STOP then
    rest=rest+dt;if rest<WAIT then return end;rest=0
    local to=water(HERE.pos);local n=0
    for _,o in ipairs(c:getAll()) do if o~=p and types.Actor.objectIsInstance(o) then n=n+1;o:teleport(to,HERE.pos+BESIDE[(n-1)%#BESIDE+1]) end end
    p:teleport(to,HERE.pos,{rotation=util.transform.rotateZ(HERE.yaw)});return
  end
  if tostring(c.id)~=last then last=tostring(c.id);timer=1 end -- the captain has to stand there before the screen gets bright
  timer=timer+dt;if timer<1 then return end;timer=0
  local g=world.mwscript.getGlobalVariables(p);local here=(tostring(c.id):find('FormId') or c.isExterior and tostring(c.worldSpaceId):find('FormId')) and 1 or 0
  if g.cyp_here~=here then g.cyp_here=here end -- for lines that are only said in Cyrodiil
  if not c.isExterior then waited=0 return end
  local far=tostring(c.worldSpaceId):find('FormId')
  if far and not done.waterfront and c.worldSpaceId==core.getFormId('CyrodiilWorld.esm',0x3c) and near(p.position,CAPTAIN.pos,6000) then
    done.waterfront=true;world.createObject(CAPTAIN.id,1):teleport(water(CAPTAIN.pos),CAPTAIN.pos,{rotation=util.transform.rotateZ(CAPTAIN.yaw)})
  elseif move and far then
    for _,a in ipairs(world.activeActors) do if a.recordId==CAPTAIN.id then move=nil
      if not types.Actor.isDead(a) then a:teleport(water(CAPTAIN.pos),CAPTAIN.pos,{rotation=util.transform.rotateZ(CAPTAIN.yaw)}) end;break end end
  elseif not far and done.ebonheart and not settled then
    for _,a in ipairs(world.activeActors) do if a.recordId=='cyp_captain_ebonheart' then settled=true
      if a.count>0 and not types.Actor.isDead(a) then for _,b in ipairs(world.activeActors) do if b~=a and b~=p and (b.position-a.position):length()<50 then a:remove();done.ebonheart=nil;break end end end;break end end
  elseif not far and not done.ebonheart and near(p.position,DOCK,8000) then
    waited=waited+1;p:sendEvent('CypFindSpot',{near=dock(),last=waited>10}) -- the player's script knows where one can stand
  end
end
local function spot(d)
  if done.ebonheart then return end;done.ebonheart=true;settled=true
  put('cyp_captain_ebonheart',world.getExteriorCell(math.floor(d.pos.x/8192),math.floor(d.pos.y/8192)),d.pos,d.yaw)
end
-- Mages Guild: guild.lua has asked where to, and faded the screen
local FEE=100;local going
local function ask(d) -- first find out who follows the player
  local p=d.player;local to=P.guides[d.to];if not to or types.Actor.inventory(p):countOf('gold_001')<FEE then return end
  going={player=p,to=to,n=0};for _,a in ipairs(world.activeActors) do if a~=p then a:sendEvent('CypFollowing',p) end end
end
local function there(t) return world.getCellById(core.getFormId('CyrodiilWorld.esm',t.cell)),V(t.x,t.y,t.z+5),util.transform.rotateZ(t.yaw) end
local function follower(a) if not going or not a:isValid() then return end;going.n=going.n+1;local c,v,r=there(going.to);a:teleport(c,v+r*V(going.n%2==0 and 60 or -60,20*going.n,0),{rotation=r,onGround=true}) end
local function go()
  if not going then return end;local p=going.player;local gold=types.Actor.inventory(p):find('gold_001');if gold and gold.count>=FEE then gold:remove(FEE);local c,v,r=there(going.to);p:teleport(c,v,{rotation=r,onGround=true}) end;going=nil
end
-- Divine Intervention: temple.lua has noticed the spell. To the chapel of the nearest city; inside, and in lands with a map of their own, the nearest by the doors
local inside;local function num(id) return ('000000'..(tostring(id):match('0x(%x+)') or '')):sub(-6):lower() end
local function temple(d)
  if not inside then inside={};for i,l in ipairs(P.near) do for c in l:gmatch('%x%x%x%x%x%x') do inside[c]=i end end end
  local i=inside[num(d.place)];if not i and d.pos then local best;for k,t in ipairs(P.temples) do local far=(t.x-d.pos.x)^2+(t.y-d.pos.y)^2;if not best or far<best then best,i=far,k end end end
  local t=P.temples[i or 1];local any=world.getCellById(core.getFormId('CyrodiilWorld.esm',t.cell))
  d.player:teleport(world.getExteriorCell(math.floor(t.x/4096),math.floor(t.y/4096),any),V(t.x,t.y,t.z+5),{rotation=util.transform.rotateZ(t.yaw)})
end
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=2,done=done,move=move,settled=settled} end,onLoad=function(d) settled=d and d.settled;done=d and d.done or {};move=d and (d.move or d.version<2 and done.waterfront) or nil end},eventHandlers={CypSpot=spot,CypGuildAsk=ask,CypFollower=follower,CypGuildGo=go,CypTemple=temple,CypBack=function(d) d.player:teleport(d.cell,d.pos) end}}
