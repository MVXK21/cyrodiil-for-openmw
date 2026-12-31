local P={{-81024,4480,5864},{83072,-126336,136}}
local core=require('openmw.core');local I=require('openmw.interfaces');local self=require('openmw.self');local t,S,i=-8,{},1;local who;local at=0
local function add(d,f) at=at+d;S[#S+1]={at,f} end;local function roll() core.sendGlobalEvent('CypTravel_ForceRoll') end
for r,p in ipairs({{-90000,-1000},{88000,-125000}}) do add(1,function() core.sendGlobalEvent('OpAt',{P[r][1],P[r][2],P[r][3],0}) end);add(6,roll);for _=1,5 do add(1.5,roll) end;add(5,function() end)
 for k=1,2 do local n=r*10+k;add(1,function() core.sendGlobalEvent('TpNext',r==1 and k==1 and 'patrol' or '') end);add(1.6,function() print('TRY PICTURE road'..n) end)
  add(1.2,function() if who and who:isValid() then I.UI.setMode('Dialogue',{target=who}) end end);add(2,function() print('TRY PICTURE talk'..n) end);add(1.2,function() I.UI.setMode() end) end end
add(1,function() print('TRY over') end)
return{eventHandlers={TpAt=function(a) who=a end},engineHandlers={onFrame=function() t=t+math.min(core.getRealFrameDuration(),.1);while S[i] and t>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end}}
