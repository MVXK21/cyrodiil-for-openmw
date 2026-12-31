-- The Emperor and the Elder Council in the White-Gold Tower (who, where and when: council_data.lua). By day the Emperor sits on his throne, around noon his council sits at the round table, at night
-- the hall is locked. Whoever comes in finds everybody in place, or nobody. When the hour strikes while the player is in the hall, they come in through the great door and take their seats, or get up
-- and leave the same way. Who is killed stays dead. State is kept in the save; seat.lua is the part that each of them carries.
local world=require('openmw.world');local core=require('openmw.core');local types=require('openmw.types');local util=require('openmw.util');local D=require('scripts.cyrodiil.council_data');local V=util.vector3
local SCRIPT,GATE,HALL='scripts/cyrodiil/seat.lua',-1737,-2250 -- the great door between the hall behind the entrance and the chamber; where people appear and disappear, at the entrance itself
local FLOOR,HAND=-94,V(880,330,0) -- the Emperor's right hand, where Ocato stands when the council does not sit
local S={who={},guards=false,sits={},coming={},going={}} -- who: ID -> person; sits: ID -> true; coming, going: ID -> since when they have been walking
local ROBE='t_imp_ex_robenib_01'
local inside,timer,last,opened=false,0,nil,nil
local seats={[D.emperor[1]]=D.emperor};for _,s in ipairs(D.seats) do seats[s[1]]=s end
local function cell() return world.getCellById(core.getFormId('CyrodiilWorld.esm',D.cell)) end
local function here(p) return p and p.cell and not p.cell.isExterior and tostring(p.cell.id):lower()==tostring(core.getFormId('CyrodiilWorld.esm',D.cell)):lower() end
local function hour() return world.getGameTime()/3600%24 end
local function wanted(id) local h,H=hour(),D.hours;if id==D.emperor[1] then return h>=H[1] and h<H[2] end;return h>=H[3] and h<H[4] end
local function person(id) -- Ocato lives here anyway (spawner.lua); the others come into being at their first session
  local o=S.who[id];if o and o:isValid() and o.count>0 then return o end
  if o then return end -- taken away by somebody
  if id=='cyp_ocato' then for _,a in ipairs(world.activeActors) do if a.recordId==id and a.count>0 then S.who[id]=a
      if types.Actor.inventory(a):countOf(ROBE)==0 then world.createObject(ROBE,1):moveInto(types.Actor.inventory(a));a:addScript('scripts/cyrodiil/robe.lua',{robe=ROBE}) end;return a end end return end -- in saves from before 0.7.4 he has other clothes
  o=world.createObject(id,1);S.who[id]=o;return o
end
local function dead(o) return types.Actor.isDead(o) end
local function carry(o) if not o:hasScript(SCRIPT) then o:addScript(SCRIPT,{}) end end -- once per frame at most: the second time would forget what the first was told
local function sit(id)
  local o,s=person(id),seats[id];if not o or dead(o) then return end
  if not o.enabled then o.enabled=true end
  o:teleport(cell(),V(s[2],s[3],s[4]),{rotation=util.transform.rotateZ(s[5])});carry(o);o:sendEvent('CypSit',{group=s[6],at=V(s[2],s[3],s[4]),yaw=s[5]});S.sits[id]=true;S.coming[id]=nil;S.going[id]=nil
end
local function gone(id) -- out of the hall. Ocato stays with the Emperor
  local o=S.who[id];S.sits[id]=nil;S.coming[id]=nil;S.going[id]=nil;if not o or not o:isValid() or dead(o) then return end
  if id=='cyp_ocato' then o:sendEvent('CypFree',{});S.stands=true;o:teleport(cell(),HAND,{rotation=util.transform.rotateZ(-math.pi/2),onGround=true}) else o.enabled=false end
end
local function all(f) f(D.emperor[1]);for _,s in ipairs(D.seats) do f(s[1]) end end
local function settle() all(function(id) if wanted(id) then sit(id) elseif id~='cyp_ocato' then gone(id) elseif person(id) and not (S.stands and not S.sits[id]) then carry(S.who[id]);gone(id) end end) end
local queue={} -- who is to come in, one after the other
local function change()
  all(function(id) if wanted(id) and not S.sits[id] and not S.coming[id] then S.coming[id]=world.getSimulationTime();queue[#queue+1]=id
    elseif not wanted(id) and S.sits[id] and not S.going[id] then local o=S.who[id];S.sits[id]=nil
      if o and o:isValid() and not dead(o) then local s=seats[id];S.going[id]=world.getSimulationTime()
        o:sendEvent('CypFree',{});if id=='cyp_ocato' then S.stands=true end;o:teleport(cell(),id==D.emperor[1] and V(s[7],s[8],-20) or V(s[7],s[8],FLOOR+20),{onGround=true});o:sendEvent('CypWalk',{to=id=='cyp_ocato' and HAND or V(HALL,math.random(-60,60),0)}) end end end)
end
local wait=0
local function enter(dt) -- the next one through the door
  wait=wait-dt;if wait>0 or #queue==0 then return end;wait=1.4;local id=table.remove(queue,1);local o,s=person(id),seats[id];if not o or dead(o) or not S.coming[id] then return end
  S.coming[id]=world.getSimulationTime();carry(o);if not o.enabled then o.enabled=true end
  if id~='cyp_ocato' then o:teleport(cell(),V(HALL,math.random(-50,50),4),{rotation=util.transform.rotateZ(math.pi/2),onGround=true}) end
  o:sendEvent('CypWalk',{to=id==D.emperor[1] and V(s[7],s[8],-30) or V(s[7],s[8],FLOOR)})
end
local function door(p,entering) -- open by day. At night it is locked, but nobody is locked in: it only shuts while the player is on the side of the entrance
  local o=world.getObjectByFormId(core.getFormId('CyrodiilWorld.esm',D.door));if not o or not o:isValid() then return end
  local h=hour();local day=h>=D.hours[1] and h<D.hours[2];if day or p.position.x>GATE+60 then opened=true elseif entering or p.position.x<GATE-60 then opened=false end
  if opened and o.enabled then o.enabled=false elseif opened==false and not o.enabled then o.enabled=true end
end
local function posts()
  if S.guards then return end;S.guards=true
  for _,g in ipairs(D.guards) do local o=world.createObject(g[1],1);o:teleport(cell(),V(g[2],g[3],g[4]),{rotation=util.transform.rotateZ(g[5]),onGround=true});o:addScript(SCRIPT,{});o:sendEvent('CypPost',{at=V(g[2],g[3],g[4]),yaw=g[5]}) end
end
local settled=0
local function onUpdate(dt)
  local p=world.players[1];if not here(p) then inside,last=false,nil;queue={} return end
  if not inside then inside=true;settled=3;opened=nil;last=world.getGameTime();door(p,true);posts();S.coming,S.going={},{};settle() return end
  if settled>0 then settled=settled-1;if settled==0 and not S.who.cyp_ocato and person('cyp_ocato') then if wanted('cyp_ocato') then sit('cyp_ocato') else carry(S.who.cyp_ocato);gone('cyp_ocato') end end end -- the spawner has placed him by now
  if dt<=0 then return end;timer=timer+dt;enter(dt);if timer<.5 then return end;timer=0
  local t=world.getGameTime();door(p,false);if last and t-last>1500 then settle() else change() end;last=t -- waited or slept here
  local now=world.getSimulationTime();for id,since in pairs(S.coming) do if now-since>75 and S.who[id] and S.who[id].enabled then sit(id) end end;for id,since in pairs(S.going) do if now-since>75 then gone(id) end end
end
local function there(o) local id=o.recordId;if S.coming[id] then sit(id) elseif S.going[id] then gone(id) end end -- arrived
local function up(o) S.sits[o.recordId]=nil;S.angry=S.angry or {};S.angry[o.recordId]=true end -- attacked: on their feet, and not back to the table as if nothing had happened
local want=wanted;wanted=function(id) return want(id) and not (S.angry and S.angry[id]) end
return{eventHandlers={CypThere=there,CypUp=up},engineHandlers={onUpdate=onUpdate,onSave=function() return{version=1,state=S} end,onLoad=function(d) if d and d.state then S=d.state end;inside=false end},
 interfaceName='CyrodiilCouncil',interface={version=1,sits=function(o) return o~=nil and S.sits[o.recordId]==true end}}
