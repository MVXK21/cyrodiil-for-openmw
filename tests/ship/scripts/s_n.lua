local I=require('openmw.interfaces');return{eventHandlers={ShowPackage=function() local p=I.AI.getActivePackage();print('TRY friend does',p and p.type,p and p.target) end}}
