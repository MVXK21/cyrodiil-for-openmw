local menu=require('openmw.menu')
return{eventHandlers={FnSave=function() print('FN saving',pcall(menu.saveGame,'pilot test','pilottest')) end,
FnLoad=function() local dir=menu.getCurrentSaveDir();for s in pairs(menu.getSaves(dir)) do print('FN loading',dir,s);menu.loadGame(dir,s);return end;print('FN no saves in',dir) end}}
