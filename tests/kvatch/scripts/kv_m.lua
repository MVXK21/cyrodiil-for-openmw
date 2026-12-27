local menu=require('openmw.menu');return{eventHandlers={KvSave=function() menu.saveGame('old');print('TRY saved') end}}
