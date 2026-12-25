-- the city guards: who stands where, what they look like, what they say, and whether they arrest a thief
local core=require('openmw.core');local types=require('openmw.types');local I=require('openmw.interfaces');local self=require('openmw.self');local t0,i,guard=nil,1,nil;types.Actor.stats.dynamic.health(self).base=5000;types.Actor.stats.dynamic.health(self).current=5000;local S,t={},10
local function add(d,f) S[#S+1]={t,f};t=t+d end;local function g(e,a) return function() core.sendGlobalEvent(e,a) end end;local function pic(n) return function() print('TRY PICTURE '..n) end end
for _,c in ipairs({'Anvil','IC','Bruma','Skingrad','Leyawiin'}) do add(7,g('City',c));add(.5,g('Count',c));if c~='Anvil' then add(1.2,g('Near',c=='Bruma' and 'f' or nil));add(.8,pic(c)) end end
add(.8,function() I.UI.setMode('Dialogue',{target=guard}) end);add(.8,pic('talk'));add(.5,function() I.UI.setMode() end);add(4,function() core.sendGlobalEvent('Steal',guard) end);add(1,pic('arrest'));add(1,function() print('GT window after the theft',I.UI.getMode());print('TRY over') end)
local function text(d) local r=core.dialogue[d.type].records[d.recordId];for _,x in ipairs(r.infos) do if x.id==d.infoId then return x.text end end end
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('GT BAD',e) end;i=i+1 end end},
 eventHandlers={Guard=function(a) guard=a end,DialogueResponse=function(d) print('GT says',d.actor.recordId,d.recordId,'|',text(d)) end}}
