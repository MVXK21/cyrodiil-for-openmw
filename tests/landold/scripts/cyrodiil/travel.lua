-- Ships between Ebonheart and the Waterfront of the Imperial City. The captains offer the journey in the usual travel window. That window can only reach
-- places in Morrowind's format, so the way to Cyrodiil leads through an empty cell called "Imperial City Waterfront", which nobody gets to see: from there
-- the player and those who follow are taken on at once.
local world=require('openmw.world');local util=require('openmw.util');local core=require('openmw.core');local types=require('openmw.types')
local P=require('scripts.cyrodiil.places');local V=util.vector3;local STOP='imperial city waterfront';local timer,waited,done,rest=0,0,{},0
local WAIT=.45 -- seconds. OpenMW tidies up once a second, starting right after a cell has loaded, and may crash if a new land is opened in the same moment
local HERE={pos=V(18540,47880,330),yaw=2.6} -- where the ship lands
local CAPTAIN={id='cyp_captain_waterfront',pos=V(18420,48080,330),yaw=2.6}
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
    for _,o in ipairs(c:getAll()) do if o~=p and types.Actor.objectIsInstance(o) then n=n+1;o:teleport(to,HERE.pos+V(-70*n,90,0),{onGround=true}) end end
    p:teleport(to,HERE.pos,{rotation=util.transform.rotateZ(HERE.yaw),onGround=true});return
  end
  timer=timer+dt;if timer<1 then return end;timer=0
  local g=world.mwscript.getGlobalVariables(p);local here=(tostring(c.id):find('FormId') or c.isExterior and tostring(c.worldSpaceId):find('FormId')) and 1 or 0
  if g.cyp_here~=here then g.cyp_here=here end -- for lines that are only said in Cyrodiil
  if not c.isExterior then waited=0 return end
  local far=tostring(c.worldSpaceId):find('FormId')
  if far and not done.waterfront and c.worldSpaceId==core.getFormId('CyrodiilWorld.esm',0x3c) and near(p.position,CAPTAIN.pos,6000) then
    done.waterfront=true;put(CAPTAIN.id,water(CAPTAIN.pos),CAPTAIN.pos,CAPTAIN.yaw)
  elseif not far and not done.ebonheart and near(p.position,DOCK,8000) then
    waited=waited+1;p:sendEvent('CypFindSpot',{near=dock(),last=waited>10}) -- the player's script knows where one can stand
  end
end
local function spot(d)
  if done.ebonheart then return end;done.ebonheart=true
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
return{engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,done=done} end,onLoad=function(d) done=d and d.done or {} end},eventHandlers={CypSpot=spot,CypGuildAsk=ask,CypFollower=follower,CypGuildGo=go}}
