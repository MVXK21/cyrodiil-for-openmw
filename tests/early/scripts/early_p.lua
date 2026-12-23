-- Teleports one second after the game starts, then every WAIT seconds, between Morrowind places only. Shows whether OpenMW itself crashes on hasty teleports.
local core=require('openmw.core');local t0,k,ts=nil,0,0
return{engineHandlers={onFrame=function() local now=core.getRealTime();t0=t0 or now;if now-t0>1 and now-ts>1.2 then k=k+1;ts=now;core.sendGlobalEvent('Early',k) end end}}
