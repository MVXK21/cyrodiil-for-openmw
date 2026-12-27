-- Who stands in the streets of Kvatch? No Daedra since 0.6.4. A new game goes there, notes them and saves; a loaded save (also of an older release, whose
-- folder has to be put into the profile by hand to make it) notes who is there at once, leaves and comes back: pictures.ps1 -name kvatch -load SAVE
local core=require('openmw.core');local types=require('openmw.types');local self=require('openmw.self');local I=require('openmw.interfaces');local t0,i=0,1
local who=function(n) return function() core.sendGlobalEvent('KvWho',n) end end;local go=function(...) local e={...};return function() core.sendGlobalEvent('KvGo',e) end end
local over={0,function() print('TRY over') end};local plaza=go(-143702,-11976,11640,0x010496)
local S={{9,plaza},{15,who('new game')},{16,function() types.Player.sendMenuEvent(self,'KvSave') end},{19,over[2]}}
return{engineHandlers={onSave=function() return{} end,onLoad=function() t0,i=0,1;S={{4,who('loaded')},{5,go(-145700,-13300,11700,0x71f7f)},{9,plaza},{15,who('back again')},{17,over[2]}} end,
 onUpdate=function(dt) if I.UI.getMode() then I.UI.setMode() end;t0=t0+dt;while S[i] and t0>S[i][1] do S[i][2]();i=i+1 end end}}
