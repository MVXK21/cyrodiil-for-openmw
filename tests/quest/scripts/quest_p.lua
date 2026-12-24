local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types')
local t0,i=nil,1
local function state(w) local q=types.Player.quests(self)['cyx_letter_quest'];local inv=types.Actor.inventory(self)
 print('QUEST',w,'stage',q and q.stage,'finished',q and q.finished,'letter',inv:countOf('cyx_letter'),'gold',inv:countOf('gold_001'),'window',I.UI.getMode()) end
local A,B='cyp_ped_00615d_15','cyx_wades_softly'
local function go(id) return function() core.sendGlobalEvent('QNear',id) end end
local function say(w) return function() print('QUEST CLICK '..w) end end
local function done(w) return function() state(w);I.UI.setMode() end end
local S={{6,function() core.sendGlobalEvent('QGo') end},{14,go(A)},{17,say('1')},{23,done('asked')},{25,go(B)},{28,say('2')},{34,done('delivered')},{36,go(A)},{39,say('3')},{45,done('returned')},{47,go(B)},{50,say('4')},{53,function() state('end');I.UI.setMode();types.Player.sendMenuEvent(self,'QSave') end},{56,function() types.Player.sendMenuEvent(self,'QLoad') end}}
return{engineHandlers={onQuestUpdate=function(q,n) print('QUEST JOURNAL',q,n) end,onSave=function() return{} end,onLoad=function() t0=nil;i=1;S={{5,function() state('after loading');core.sendGlobalEvent('QCount') end}} end,
 onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('QUEST BAD',e) end;i=i+1 end end},
 eventHandlers={QTalk=function(a) print('QUEST talking to',a.recordId,types.NPC.record(a).name);I.UI.setMode('Dialogue',{target=a}) end}}
