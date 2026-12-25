-- pictures of the pine at the castle wall of Bruma, the last one that ran through a wall
local core=require('openmw.core');local self=require('openmw.self');local t0,i=nil,1;local S,t={},10
local function look(n,x,y,z,tx,ty,wait) S[#S+1]={t,function() core.sendGlobalEvent('At',{x,y,z,math.atan2(tx-x,ty-y)}) end};t=t+wait;S[#S+1]={t,function() print('TRY PICTURE '..n,self.position) end};t=t+1 end
look('a',26927,148277,25679,27827,148277,10);look('b',27827,147377,25711,27827,148277,4);look('c',28527,147577,25655,27827,148277,4);look('d',27127,148977,25783,27827,148277,4)
S[#S+1]={t,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
