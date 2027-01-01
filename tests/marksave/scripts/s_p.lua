local types=require('openmw.types');local self=require('openmw.self')
return{eventHandlers={MsSave=function() types.Player.sendMenuEvent(self,'FnSave') end}}
