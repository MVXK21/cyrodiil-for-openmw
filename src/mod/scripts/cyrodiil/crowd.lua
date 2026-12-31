-- The districts of the Imperial City lie side by side with high walls between them. Nobody sees over those, but a few hundred people at once are more than a PC likes. So those of
-- other districts rest (disabled) until the player comes near a passage into theirs, sees them through one, or is high enough to look over the walls. Who is close by never rests,
-- nor does anybody who is after somebody or walks with somebody: that only they know themselves, so they are asked first (follow.lua).
local world=require('openmw.world');local types=require('openmw.types');local core=require('openmw.core');local GATES=require('scripts.cyrodiil.cities').gates
local X,Y,PALACE,WALL,HIGH,LOW,CLOSE=28672,63424,4450,9500,4750,4100,1400 -- the middle of the city, how far the palace wall and the outer wall are from it, height from which one sees over them, and over those of the university and the prison
local NEAR,SIDE=2400,300 -- from how far off the next district counts (who is in sight there wakes, and nobody else); how far beside its middle a line of sight may pass, with room for people who walk and for the time until the next look
local ISLES={{'university',37952,47328,3300},{'prison',37440,78592,3300}}
local resting,unseen,timer,was={},{},0,nil
local function partAt(px,py)
  for _,i in ipairs(ISLES) do if (px-i[2])^2+(py-i[3])^2<i[4]^2 then return i[1] end end
  local x,y=px-X,py-Y;local r=math.sqrt(x*x+y*y);if r<PALACE then return 'palace' end;if r>WALL then return 'outside' end
  return math.floor((math.deg(math.atan2(y,x))+30)%360/60) -- six districts of equal size
end
local ends={};for i,g in ipairs(GATES) do -- which two parts a passage joins: well before each end, as some passages run askew
  local x,y=(g[1]+g[3])/2,(g[2]+g[4])/2;local d=math.sqrt((g[3]-g[1])^2+(g[4]-g[2])^2);local ux,uy=(g[3]-g[1])/d,(g[4]-g[2])/d
  ends[i]={x,y,partAt(g[1]-ux*900,g[2]-uy*900),partAt(g[3]+ux*900,g[4]+uy*900)} end
-- Within the parts that are not out of the question, most people are still behind some house. sight.lua (player) looks for them with rays, also from where the player will be a moment later, and
-- tells who can be seen. The others rest too, unless they are close. And nobody wakes together with fifty others: that made the game stumble at every passage. So a few per frame, the nearest first.
local PER_FRAME,TURN=3,.2;local slow=0;local turn=0;local since,queue,left={},{},nil -- unseen: id -> true; since: id -> when somebody woke; queue: who is to wake; left: where the player was
local function wake(o) if o:isValid() and o.count>0 then o.enabled=true end end
-- An answer takes a few frames, too long when the player runs. So everybody far off is asked about once a second, and a fresh yes counts. No answer, no rest.
local ASK,FRESH=.7,1.3;local asked,free,recheck={},{},false -- asked, free: id -> when they were asked, and said yes. recheck: a save from before 0.7.5, in which nobody was asked
local function query(o,now) if now-(asked[o.id] or -9)>=ASK then asked[o.id]=now;if not o:hasScript('scripts/living_morrowind/lm_follower.lua') then o:sendEvent('CypMayRest') end end end
local function rest(o,now) if now-(free[o.id] or -9)>FRESH then return false end;o.enabled=false;resting[o.id]=o;free[o.id]=nil;return true end
local function onUpdate(dt)
  timer=timer+dt;local p=world.players[1];local c=p and p.cell;if not c then return end
  if recheck then recheck=false;for k,o in pairs(resting) do wake(o);resting[k]=nil end end
  local v=p.position;local mine;local now=core.getSimulationTime() -- mine nil: nobody rests
  if c.isExterior and tostring(c.worldSpaceId):find('FormId') then
    if v.z<HIGH and math.abs(v.x-X)<25000 and math.abs(v.y-Y)<25000 then mine=partAt(v.x,v.y) end
  else left=nil return end -- indoors nothing changes
  local new=not left or (v-left):length()>1500;left=v -- out of a door, or teleported: whoever may be in sight has to be there at once
  slow=slow*.9+dt*.1;local n=dt>math.max(.045,slow*1.6) and #queue<12 and 0 or slow>.018 and 1 or PER_FRAME -- with many mods one person takes a tenth of a second the first time: one at a time, and a breath in between
  for _=1,math.min(n,#queue) do local o=table.remove(queue);if resting[o.id] then wake(o);resting[o.id]=nil;since[o.id]=now end end
  if mine==was and not new and timer<TURN then return end;was,timer,turn=mine,0,turn+1
  local awake,through={},{} -- districts beyond a passage close by; passages one may look through
  if mine then awake[mine]=true;for _,g in ipairs(ends) do if g[3]==mine or g[4]==mine then through[#through+1]=g
    if (g[1]-v.x)^2+(g[2]-v.y)^2<NEAR^2 then awake[g[3]]=true;awake[g[4]]=true end end end end
  local function seen(o)
    local x,y=o.x-v.x,o.y-v.y;local l=x*x+y*y
    for _,g in ipairs(through) do local a,b=g[1]-v.x,g[2]-v.y;local t=(a*x+b*y)/l;if t>0 and t<1 and (a-t*x)^2+(b-t*y)^2<SIDE^2 then return true end end
  end
  local function hidden(o) local w=o.position;local q=partAt(w.x,w.y) -- behind the walls of another district
    return not awake[q] and q~='outside' and not (v.z>LOW and type(q)=='string' and q~='palace') and (w-v):length()>CLOSE and not seen(w) end
  if new then unseen={} end;queue={};local ask={}
  for k,o in pairs(resting) do
    if not o:isValid() then resting[k]=nil
    elseif not mine or new and not hidden(o) then wake(o);resting[k]=nil;since[k]=now
    elseif hidden(o) then unseen[k]=true -- until sight.lua says otherwise
    else local d=(o.position-v):length();if d<CLOSE or not unseen[k] then queue[#queue+1]=o else ask[#ask+1]={k,at=o.position} end end end
  table.sort(queue,function(a,b) return (a.position-v):length()>(b.position-v):length() end) -- taken from the end
  if not mine then return end
  local n=0;for _,a in ipairs(world.activeActors) do
    if a.type==types.NPC and a.enabled and (a.recordId:find('^cyp_') or a.recordId:find('^pc_m1_guard')) and not a:hasScript('scripts/cyrodiil/traveler.lua') and not types.Actor.isDead(a) then local k=a.id
      local far=(a.position-v):length()>CLOSE;if far then query(a,now) end
      if hidden(a) then unseen[k]=true;rest(a,now) elseif far and unseen[k] and now-(since[k] or 0)>5 and n<PER_FRAME*4 and rest(a,now) then n=n+1 elseif not far then unseen[k]=nil elseif turn%4==0 then ask[#ask+1]={k,who=a} end end end
  p:sendEvent('CypLook',ask)
end
local function put(o) resting[o.id]=o;unseen[o.id]=true;o.enabled=false end -- spawner.lua: somebody new, while the player walks up to the city
local function saw(d) for _,k in ipairs(d.seen) do unseen[k]=nil;local o=resting[k];if o then queue[#queue+1]=o end end;for _,k in ipairs(d.gone) do unseen[k]=true end end
return{interfaceName='CyrodiilCrowd',interface={version=1,put=put,near=function(v) return (v.x-X)^2+(v.y-Y)^2<WALL^2 end},eventHandlers={CypSaw=saw,CypRests=function(o) free[o.id]=core.getSimulationTime() end},engineHandlers={onUpdate=onUpdate,onSave=function() return{version=2,resting=resting} end,onLoad=function(d) resting=d and d.resting or {};recheck=d~=nil and d.version<2;asked,free={},{};was,left=nil,nil end}}
