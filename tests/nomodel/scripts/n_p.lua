-- pictures of places where Oblivion has SpeedTrees or models of the Shivering Isles, which cannot be shown: nothing odd may be seen there
local core=require('openmw.core');local self=require('openmw.self');local P=require('scripts.places');local t0,i=nil,1;local S,t={},10
for _,p in ipairs(P) do S[#S+1]={t,function() core.sendGlobalEvent('At',p) end};t=t+(p[3] and 9 or 5);S[#S+1]={t,function() print('TRY PICTURE '..p[1],self.cell.name,self.position) end};t=t+1 end
S[#S+1]={t,function() print('TRY over') end}
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do S[i][2]();i=i+1 end end}}
