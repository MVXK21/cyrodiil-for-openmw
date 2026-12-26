-- a real save in a big mod list: goes to the places of the bugs of 24 December, counts who is there, takes pictures
local core=require('openmw.core');local self=require('openmw.self');local t0,i=nil,1;local S,t={},26;local wait
local function look(n,w,x,y,z,tx,ty,wait) S[#S+1]={t,function() core.sendGlobalEvent('At',{x,y,z,math.atan2(tx-x,ty-y),w}) end};t=t+wait;S[#S+1]={t,function() print('TRY PICTURE '..n,'paused',core.isWorldPaused());core.sendGlobalEvent('Who',n) end};t=t+3 end
S[1]={6,function() if core.isWorldPaused() then wait=true;print('TRY CLICK 640 375 resume') end end}
S[2]={13,function() if core.isWorldPaused() then core.sendGlobalEvent('Resume') end end} -- in case the click missed the box
S[3]={16,function() print('TRY PICTURE start');core.sendGlobalEvent('Who','start') end}
S[4]={25,function() core.sendGlobalEvent('Who','start, later') end}
look('waterfront',0x023777,18920,47780,278,18920,48300,25);look('bridge',0x023777,5100,63424,1030,3104,63424,14);look('bruma',0x003497,27827,147377,25711,27827,148277,20);look('leyawiin',0x00615d,92624,-145360,143,92704,-145200,20)
S[#S+1]={t,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;if wait and not core.isWorldPaused() then wait=nil;print('TRY DONE resume') end;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
