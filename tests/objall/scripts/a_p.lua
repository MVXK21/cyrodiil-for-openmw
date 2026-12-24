local I=require('openmw.interfaces');return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end end}}
