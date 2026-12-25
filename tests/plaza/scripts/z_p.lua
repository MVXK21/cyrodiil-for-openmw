-- pictures of the round plaza at the Waterfront, where our trees grew through the paving, and of other spots where one was taken away
local core=require('openmw.core');local self=require('openmw.self');local t0,i=nil,1;local S,t={},10
local function look(n,x,y,z,tx,ty,wait) S[#S+1]={t,function() core.sendGlobalEvent('At',{x,y,z,math.atan2(tx-x,ty-y)}) end};t=t+wait;S[#S+1]={t,function() print('TRY PICTURE '..n,self.position) end};t=t+1 end
look('a',18920,47780,278,18920,48300,8);look('b',19500,48330,278,19000,48050,2);look('c',19000,47350,278,18900,47700,2);look('d',20250,47500,278,20100,47850,2)
look('e',25350,32600,560,25613,32733,8);look('f',44600,-31200,1290,44817,-31006,8)
S[#S+1]={t,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
