-- Does water run down? The game is stopped at eight moments a twentieth of a second apart, for a picture each (pictures.ps1 -name down -secs 75); tests/shift.ps1 then tells how far the pattern moved
local core=require('openmw.core');local I=require('openmw.interfaces');local camera=require('openmw.camera');local util=require('openmw.util')
-- name, cell, where it is, distance, height of the camera above it, side
local L={{'pond',0x5fc6,89747,92761,5449,900,350,3},{'cave',0x1662f,874,-2914,-619,450,60,1}}
local n,step,t,shot=1,'start',0,1
local function to(s) step=s;t=0 end
return{eventHandlers={DnStopped=function() if step=='run1' then to('stop1') end end},engineHandlers={onFrame=function()
 if I.UI.getMode() then I.UI.setMode() end;t=t+core.getRealFrameDuration();local e=L[n];if not e then return end
 if step=='start' and t>(n==1 and 9 or 1) then core.sendGlobalEvent('DnGo',{e[3],e[4]-300,e[5]+e[7],e[2],0});to('there')
 elseif step=='there' and t>5 then local a=e[8]*math.pi/2;camera.setMode(camera.MODE.Static);camera.setStaticPosition(util.vector3(e[3]-math.sin(a)*e[6],e[4]-math.cos(a)*e[6],e[5]+e[7]));camera.setYaw(a);camera.setPitch(math.atan2(e[7],e[6]));core.sendGlobalEvent('DnRun',.3);to('run1')
 elseif step=='stop1' and t>.3 then print('TRY PICTURE '..e[1]..shot);to('shot')
 elseif step=='shot' and t>1 then shot=shot+1;if shot<9 then core.sendGlobalEvent('DnRun',.05);to('run1') else shot=1;core.sendGlobalEvent('DnRun',.01);n=n+1;to('start');if not L[n] then print('TRY over') end end end end}}
