-- The Emperor and the Elder Council in the White-Gold Tower (who, where and when: council_data.lua). By day the Emperor sits on his throne, around noon his council sits at the round table, at night
-- the hall is locked. Whoever comes in finds everybody in place, or nobody. When the hour strikes while the player is in the hall, they come in through the great door and take their seats, or get up
-- and leave the same way. Whoever was struck or drawn into a fight stays away for a day. Who is killed stays dead. When the Emperor dies, the hall is shut for three days, and the global CYP_emperor_dead
-- tells the dialogue how far the news has come (STAGES). State is kept in the save; seat.lua is the part that each of them carries.
local world=require('openmw.world');local core=require('openmw.core');local types=require('openmw.types');local util=require('openmw.util');local D=require('scripts.cyrodiil.council_data');local V=util.vector3
local SCRIPT,GATE,HALL='scripts/cyrodiil/seat.lua',-1737,-2250 -- the great door between the hall behind the entrance and the chamber; where people appear and disappear, at the entrance itself
local FLOOR,HAND=-94,V(880,330,0) -- the Emperor's right hand, where Ocato stands when the council does not sit
local DAY=86400;local STAGES={0,1,3,5,14} -- days after the Emperor's death: at once those in the hall know it, then the Imperial City; the council meets again; all the cities; the countryside and the captains
local S={who={},guards=false,sits={},coming={},going={},angry={},fights={}} -- who: ID -> person; sits: ID -> true; coming, going: ID -> since when they have been walking. angry: ID -> when they were struck; fights: ID -> true; death: when the Emperor died; out: the player has left the hall since; told: the player knows what they have done
local ROBE='t_imp_ex_robenib_01';local HIS,OLD={robe='cyp_robe_emperor',amulet='cyo_amuletofkings'},{'t_imp_ex_robenib_02','exquisite_amulet_01'} -- the Emperor's robe and amulet, and what he wore in 0.7.4
local inside,timer,last,opened=false,0,nil,nil
local seats={[D.emperor[1]]=D.emperor};for _,s in ipairs(D.seats) do seats[s[1]]=s end
local function cell() return world.getCellById(core.getFormId('CyrodiilWorld.esm',D.cell)) end
local function here(p) return p and p.cell and not p.cell.isExterior and tostring(p.cell.id):lower()==tostring(core.getFormId('CyrodiilWorld.esm',D.cell)):lower() end
local function hour() return world.getGameTime()/3600%24 end
local function stage() if not S.death then return 0 end;local d,n=(world.getGameTime()-S.death)/DAY,1;for k,v in ipairs(STAGES) do if d>=v then n=k end end;return n end
local function mourning() return S.death~=nil and stage()<3 end
local function wanted(id) if S.fights[id] or S.angry[id] or S.death and (id==D.emperor[1] or mourning()) then return false end;local h,H=hour(),D.hours;if id==D.emperor[1] then return h>=H[1] and h<H[2] end;return h>=H[3] and h<H[4] end
local function person(id) -- Ocato lives here anyway (spawner.lua); the others come into being at their first session
  local o=S.who[id];if o and o:isValid() and o.count>0 then return o end
  if o then return end -- taken away by somebody
  if id=='cyp_ocato' then for _,a in ipairs(world.activeActors) do if a.recordId==id and a.count>0 then S.who[id]=a
      if types.Actor.inventory(a):countOf(ROBE)==0 then world.createObject(ROBE,1):moveInto(types.Actor.inventory(a));a:addScript('scripts/cyrodiil/robe.lua',{robe=ROBE}) end;return a end end return end -- in saves from before 0.7.4 he has other clothes
  o=world.createObject(id,1);S.who[id]=o;return o
end
local function dead(o) return types.Actor.isDead(o) end
local function carry(o) if not o:hasScript(SCRIPT) then o:addScript(SCRIPT,{}) end end -- once per frame at most: the second time would forget what the first was told
local function attire(o) -- in a save of 0.7.4 he has neither
  local bag=types.Actor.inventory(o);if S.dressed then return end;S.dressed=true;if bag:countOf(HIS.robe)>0 then return end
  for _,i in ipairs(OLD) do local x=bag:find(i);if x then x:remove() end end
  for _,i in pairs(HIS) do if bag:countOf(i)==0 then world.createObject(i,1):moveInto(bag) end end;o:addScript('scripts/cyrodiil/robe.lua',HIS)
end
local function sit(id)
  local o,s=person(id),seats[id];if not o or dead(o) then return end
  if not o.enabled then o.enabled=true end;if id==D.emperor[1] then attire(o) end
  o:teleport(cell(),V(s[2],s[3],s[4]),{rotation=util.transform.rotateZ(s[5])});carry(o);o:sendEvent('CypSit',{group=s[6],at=V(s[2],s[3],s[4]),yaw=s[5]});S.sits[id]=true;S.coming[id]=nil;S.going[id]=nil;if id=='cyp_ocato' then S.stands=nil end
end
local function gone(id) -- out of the hall, unless there is still a fight. Ocato stays beside the throne
  if S.fights[id] then return end;local o=S.who[id];S.sits[id]=nil;S.coming[id]=nil;S.going[id]=nil;if not o or not o:isValid() or dead(o) then return end
  if id=='cyp_ocato' then o:sendEvent('CypFree',{});S.stands=true;o:teleport(cell(),HAND,{rotation=util.transform.rotateZ(-math.pi/2),onGround=true}) else o.enabled=false end
end
local function all(f) f(D.emperor[1]);for _,s in ipairs(D.seats) do f(s[1]) end end
local function settle() all(function(id) if wanted(id) then sit(id) elseif id~='cyp_ocato' then gone(id) elseif person(id) and not (S.stands and not S.sits[id]) then carry(S.who[id]);gone(id) end end) end
local function leave(id) -- walks out, or to the throne
  local o=S.who[id];if not o or not o:isValid() or dead(o) or not o.enabled then return end;S.going[id]=world.getSimulationTime();carry(o);o:sendEvent('CypWalk',{to=id=='cyp_ocato' and HAND or V(HALL,math.random(-60,60),0)})
end
local function forgive() -- a day later they come back. Those who are not here forget their quarrel when they sit down
  for id,t in pairs(S.angry) do if world.getGameTime()-t>=DAY then S.angry[id]=nil;S.fights[id]=nil;local o=S.who[id];if o and o:isValid() and o.enabled and not dead(o) then carry(o);o:sendEvent('CypPeace',{}) end end end
end
local queue={} -- who is to come in, one after the other
local function change()
  all(function(id) if wanted(id) and not S.sits[id] and not S.coming[id] then S.coming[id]=world.getSimulationTime();queue[#queue+1]=id
    elseif not wanted(id) and S.sits[id] and not S.going[id] then local o=S.who[id];S.sits[id]=nil
      if o and o:isValid() and not dead(o) then local s=seats[id]
        o:sendEvent('CypFree',{});o:teleport(cell(),id==D.emperor[1] and V(s[7],s[8],-20) or V(s[7],s[8],FLOOR+20),{onGround=true});leave(id) end end end)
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
  local h=hour();local day=h>=D.hours[1] and h<D.hours[2] and not mourning();if day or p.position.x>GATE+60 then opened=true elseif entering or p.position.x<GATE-60 then opened=false end
  if opened and o.enabled then o.enabled=false elseif opened==false and not o.enabled then o.enabled=true end
end
local function posts()
  if S.guards then return end;S.guards=true
  for _,g in ipairs(D.guards) do local o=world.createObject(g[1],1);o:teleport(cell(),V(g[2],g[3],g[4]),{rotation=util.transform.rotateZ(g[5]),onGround=true});o:addScript(SCRIPT,{});o:sendEvent('CypPost',{at=V(g[2],g[3],g[4]),yaw=g[5]}) end
end
local settled,news=0,1
local function herald(p,dt) -- wherever the player is
  news=news+dt;if news<.5 then return end;news=0
  local o=S.who[D.emperor[1]];if not S.death and o and o:isValid() and dead(o) then S.death=world.getGameTime() end
  local g=world.mwscript.getGlobalVariables(p);local n=stage();if g.cyp_emperor_dead~=n then g.cyp_emperor_dead=n end
end
local function onUpdate(dt)
  local p=world.players[1];if not p then return end;herald(p,dt);if not here(p) then inside,last=false,nil;queue={};if S.death then S.out=true end return end
  if not inside then inside=true;forgive();if S.out then local o=S.who[D.emperor[1]];if o and o:isValid() and dead(o) and o.enabled then o.enabled=false end end -- they have carried him away
    settled=3;opened=nil;last=world.getGameTime();door(p,true);posts();S.coming,S.going={},{};settle() return end
  if settled>0 then settled=settled-1;if settled==0 and not S.who.cyp_ocato and person('cyp_ocato') then if wanted('cyp_ocato') then sit('cyp_ocato') else carry(S.who.cyp_ocato);gone('cyp_ocato') end end end -- the spawner has placed him by now
  if dt<=0 then return end;timer=timer+dt;enter(dt);if timer<.5 then return end;timer=0
  local t=world.getGameTime();door(p,false);forgive();if last and t-last>1500 then settle() else change() end;last=t -- waited or slept here
  local now=world.getSimulationTime();for id,since in pairs(S.coming) do if now-since>75 and S.who[id] and S.who[id].enabled then sit(id) end end;for id,since in pairs(S.going) do if now-since>75 then gone(id) end end
end
local function there(o) local id=o.recordId;if S.coming[id] then sit(id) elseif S.going[id] then gone(id) end end -- arrived
local function up(o) local id=o.recordId;if not seats[id] then return end;S.sits[id],S.coming[id],S.going[id]=nil,nil,nil;S.angry[id]=world.getGameTime();S.fights[id]=true;if id=='cyp_ocato' then S.stands=nil end end -- attacked: on their feet, and not back to the table as if nothing had happened
local function calm(o) local id=o.recordId;if S.fights[id] then S.fights[id]=nil;if inside and not wanted(id) then leave(id) end end end
local function died(d) -- seat.lua: and whether it was the player
  S.death=S.death or world.getGameTime();if d.player and not S.told then S.told=true;news=1;world.players[1]:sendEvent('CypDoom') end
end
return{eventHandlers={CypThere=there,CypUp=up,CypCalm=calm,CypEmperorDied=died},engineHandlers={onUpdate=onUpdate,onSave=function() return{version=2,state=S} end,onLoad=function(d) if d and d.state then S=d.state end;S.fights=S.fights or {};if not S.angry or d.version<2 then S.angry={} end;inside=false end},
 interfaceName='CyrodiilCouncil',interface={version=2,stage=stage,sits=function(o) return o~=nil and S.sits[o.recordId]==true end}}
