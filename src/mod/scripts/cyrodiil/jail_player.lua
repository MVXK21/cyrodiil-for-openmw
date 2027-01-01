-- Sees what scripts of the world cannot: that a guard has settled the player's bounty, by jail or by a fine, what was taken away, and when the time in jail is over (jail.lua).
local self=require('openmw.self');local core=require('openmw.core');local types=require('openmw.types');local I=require('openmw.interfaces');local ui=require('openmw.ui');local util=require('openmw.util')
local L=core.l10n('CyrodiilMap');local Player,Actor=types.Player,types.Actor
local here=false -- in Cyrodiil, before the game sends the player to a prison in Morrowind
local guard,bag,age=false,nil,0 -- who is spoken to; what the player carried a moment ago, while there was a bounty
local settled -- what went missing, if it was not clear yet that the bounty was settled with a guard
local term -- time in jail: {since=, place=, t=, over=, sent=}
local chest -- {what was in it, whose it is}
local black,late
local function cyrodiil(c) return tostring(c.isExterior and c.worldSpaceId or c.id):find('FormId')~=nil end
local function count(inv) local l={};for _,i in ipairs(inv:getAll()) do l[i.recordId]=(l[i.recordId] or 0)+i.count end;l.gold_001=nil;return l end
local function less(a,b) local l={};for id,n in pairs(a) do local m=n-(b[id] or 0);if m>0 then l[id]=m end end;return l end -- what is in a and no longer in b
local function shade() if not black then black=ui.create{layer='FadeToBlack',type=ui.TYPE.Image,props={relativeSize=util.vector2(1,1),resource=ui.texture{path='white'},color=util.color.rgb(0,0,0)}} end end
local function clear() if black then black:destroy();black=nil end end
local function seize(missing) settled=nil;core.sendGlobalEvent('CypSeize',{player=self.object,missing=missing}) end
local function talking(dt) -- every frame, because jail and fine take the goods in the moment in which the bounty goes
  if Player.getCrimeLevel(self)>0 then age=age+dt;if not bag or age>.2 then bag=count(Actor.inventory(self));age=0 end
  elseif bag then settled=less(bag,count(Actor.inventory(self)));bag=nil;age=0;if guard then seize(settled) end end -- the Thieves Guild settles a bounty too, and takes nothing away
end
local function serving(mode,dt)
  term.real=term.real+dt;local c=self.cell;if not c then return end
  local place=tostring(c.id);if place~=term.place then term.place=place;term.t=0 end;term.t=term.t+dt
  if term.real>.5 then shade() end
  if mode=='Jail' then return end
  if not term.sent then local x=term.t%1;if x>.35 and x<.65 then term.sent=true;term.t=0;core.sendGlobalEvent('CypReleased',{player=self.object,since=term.since}) end -- not in the moment in which OpenMW tidies up, see travel.lua
  elseif cyrodiil(c) and c.isExterior and term.t>.2 or term.t>8 then
    if not term.sky then term.sky=5+math.min(150,math.ceil((core.getGameTime()-term.since)/86400*1.5)) end -- see weather.lua
    if term.sky>0 then term.sky=term.sky-1;if cyrodiil(c) and c.isExterior then core.sendGlobalEvent('CypSkyNow') end else term=nil;clear() end end -- arrival.lua goes on from here
end
local function onFrame()
  local c=self.cell;if not c then return end;local mode=I.UI.getMode();local dt=math.min(core.getRealFrameDuration(),.1)
  if term then serving(mode,dt) return end
  if mode~='Jail' then here=cyrodiil(c) end
  if here and mode=='Dialogue' then talking(dt) elseif mode~='Dialogue' then bag=nil;age=age+dt;if settled and age>2 then settled=nil end end -- jail begins a moment after the conversation is over
  if late and not mode and not core.isWorldPaused() then late=nil;ui.showMessage(L('jail')) end -- after the game's own message, which names fewer days
end
local function theirs(o) -- would taking something out of this be theft?
  if Actor.objectIsInstance(o) then return not Actor.isDead(o) end
  local w=o.owner;if w.recordId then return true end;if not w.factionId then return false end
  local r=types.NPC.getFactionRank(self,w.factionId) or 0;return r==0 or r<(w.factionRank or 0)
end
local function inside(o) return Actor.objectIsInstance(o) and Actor.inventory(o) or types.Container.content(o) end
local function onMode(d)
  if d.newMode=='Dialogue' and d.arg then local a=d.arg;guard=a.type==types.NPC and (types.NPC.record(a).class=='guard' or a.recordId:find('guard')~=nil) end
  if d.newMode=='Container' and d.arg and d.arg:isValid() and theirs(d.arg) then chest={d.arg,count(inside(d.arg))}
  elseif d.oldMode=='Container' and d.newMode~='Container' and chest then
    if chest[1]:isValid() then local took=less(chest[2],count(inside(chest[1])));if next(took) then core.sendGlobalEvent('CypStole',took) end end;chest=nil end
  if d.newMode=='Jail' and here and not term then
    if settled then seize(settled) end
    term={since=core.getGameTime(),place=tostring(self.cell.id),t=0,real=0};core.sendGlobalEvent('CypJailed',self.object) end
end
return{engineHandlers={onFrame=onFrame,onSave=function() return{since=term and term.since} end,onLoad=function(d) clear();term=d and d.since and {since=d.since,place='',t=0,real=0} or nil end},
 eventHandlers={UiModeChanged=onMode,CypDaysPassed=function() late=true end}}
