local menu=require('openmw.menu')
return{eventHandlers={USave=function() menu.saveGame('objects test','objectstest') end,ULoad=function() local d=menu.getCurrentSaveDir();for s in pairs(menu.getSaves(d)) do menu.loadGame(d,s);return end end}}
