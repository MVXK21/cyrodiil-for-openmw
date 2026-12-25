local menu=require('openmw.menu')
return{eventHandlers={SaveOld=function() menu.saveGame('old');print('TRY saved') end}}
