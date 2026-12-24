local menu=require('openmw.menu')
return{eventHandlers={QSave=function() menu.saveGame('quest test','questtest') end,QLoad=function() local d=menu.getCurrentSaveDir();for s in pairs(menu.getSaves(d)) do menu.loadGame(d,s);return end;print('QUEST BAD no save') end}}
