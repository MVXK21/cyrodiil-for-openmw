-- frame rate in the cities. openfps1: the open cities; openfps: a release up to 0.6, where they were lands of their own (the profile must name that folder)
local core=require('openmw.core');local self=require('openmw.self');local nearby=require('openmw.nearby');local I=require('openmw.interfaces');local OPEN=false
local L={{'Chorrol',-64640,92300,14330,0,0x00084b},{'Imperial City, Market',33000,70500,3650,-2.6,0x01bd35},{'Imperial City, Arboretum',33600,55500,3700,0,0x0177f9},{'Imperial City, Green Emperor Way',26700,60200,3800,.5,0x014973},{'Skingrad',-68217,5145,6863,.8,0x00a787},{'outside the Imperial City',35000,75500,3300,3.6,0x023777}}
local asked,told,fine;local t0,k,ts,fr=nil,0,0,{}
return{engineHandlers={onFrame=function() local now=core.getRealTime();t0=t0 or now
 if core.isWorldPaused() then if now-t0>6 and not asked then asked=true;print('TRY CLICK 640 375 resume') end;if now-t0>14 and now-(told or 0)>1 then told=now;core.sendGlobalEvent('Resume') end elseif asked and not fine then fine=true;print('TRY DONE resume') end
 if k==0 and now-t0<(asked and 28 or 14) then return end
 if k==0 or now-ts>(asked and 32 or 22) then
  if #fr>5 then table.sort(fr);print(('TRY FPS %-34s median %.0f slowest5%% %.0f people %d'):format(L[k][1],1/fr[math.floor(#fr/2)],1/fr[math.max(1,math.floor(#fr*.95))],#nearby.actors));print('TRY PICTURE f'..k) end
  k=k+1;ts=now;fr={};local s=L[k];if s then core.sendGlobalEvent('At',{s[2],s[3],s[4],s[5],OPEN and 0x023777 or s[6]}) else print('TRY over');ts=now+1e6 end return end
 if now-ts>(asked and 22 or 14) then fr[#fr+1]=core.getRealFrameDuration() end end}}
