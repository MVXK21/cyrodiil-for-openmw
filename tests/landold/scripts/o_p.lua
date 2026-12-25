local core=require('openmw.core');local t0,i=nil,1;local types=require('openmw.types')
local S={{10,function() core.sendGlobalEvent('Sail') end},{20,function() core.sendGlobalEvent('Who') end},{21,function() types.Player.sendMenuEvent(require('openmw.self'),'SaveOld') end},{25,function() print('TRY over') end}}
local L={{8,function() core.sendGlobalEvent('Who') end},{9,function() print('TRY over') end}}
local list=S
return{eventHandlers={},engineHandlers={onLoad=function() list=L;t0=nil;i=1 end,onFrame=function() local n=core.getRealTime();t0=t0 or n;while list[i] and n-t0>list[i][1] do list[i][2]();i=i+1 end end}}
