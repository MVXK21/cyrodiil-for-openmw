local I=require('openmw.interfaces');local core=require('openmw.core');local nearby=require('openmw.nearby');local self=require('openmw.self')
return{eventHandlers={UiModeChanged=function(d) if d.newMode then core.sendGlobalEvent('Mode',d.newMode);I.UI.setMode() end end,Shut=function() I.UI.setMode() end,
 Path=function(d) local st=nearby.findPath(self.position,d[2],{includeFlags=nearby.NAVIGATOR_FLAGS.Walk+nearby.NAVIGATOR_FLAGS.OpenDoor,destinationTolerance=150});local n='?';for a,b in pairs(nearby.FIND_PATH_STATUS) do if b==st then n=a end end;print('GT way to the bed',d[1],n) end}}
