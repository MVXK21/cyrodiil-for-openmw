-- pictures from the long bridge between the Imperial City and the road to Chorrol, where branches ran through the towers. Height of the roadway: 1026
local core=require('openmw.core');local self=require('openmw.self');local t0,i=nil,1;local S,t={},10
local function look(n,x,y,z,tx,ty,wait) S[#S+1]={t,function() core.sendGlobalEvent('At',{x,y,z,math.atan2(tx-x,ty-y)}) end};t=t+wait;S[#S+1]={t,function() print('TRY PICTURE '..n,self.position) end};t=t+1 end
look('a',11200,63424,1030,13344,63424,8);look('b',6000,63424,1030,8224,63424,4);look('c',10400,63424,1030,8224,63424,4);look('d',5100,63424,1030,3104,63424,4)
look('e',12500,63300,1030,13700,62700,4);look('f',9600,63424,1030,8800,63300,4);look('g',6700,63500,1030,7500,64100,4)
S[#S+1]={t,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
