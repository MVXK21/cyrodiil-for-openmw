local menu=require('openmw.menu');return{eventHandlers={OcSave=function() menu.saveGame('old');print('TRY saved') end}}
