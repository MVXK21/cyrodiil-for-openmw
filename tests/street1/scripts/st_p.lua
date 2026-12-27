-- pictures at street level in the open cities, four in each
local core=require('openmw.core');local I=require('openmw.interfaces');local L={
{'Bravil0',60752,-40316,576,0.95},
{'Bravil1',102429,-61319,60,-0.97},
{'Bravil2',71941,-36273,748,-1.61},
{'Bravil3',64219,-32620,642,2.67},
{'Cheydinhal0',114659,96517,8098,2.30},
{'Cheydinhal1',124660,87926,7352,-0.87},
{'Cheydinhal2',116453,88779,7163,0.67},
{'Cheydinhal3',123367,95486,7178,-2.23},
{'Market0',28568,70783,3665,1.87},
{'Market1',34978,67179,3667,-0.85},
{'Market2',33586,71974,3341,-2.60},
{'Market3',31155,68255,3606,0.63},
{'Elven0',24570,67672,3600,0.08},
{'Elven1',28318,72567,3616,-2.35},
{'Elven2',21952,69982,3505,1.92},
{'Elven3',27935,69104,3648,-1.60},
{'Prison0',36744,76989,2967,0.48},
{'Prison1',38451,79730,2960,-2.54},
{'Prison2',38828,77358,2986,-1.14},
{'Prison3',36374,80009,2968,2.70},
{'Chorrol1',-72354,89983,13972,0.92},
{'Chorrol2',-66433,100081,14526,2.69},
{'Chorrol3',-64389,92173,14184,-0.02},
{'AnvilCastle0',-186951,-40085,580,0.02},
}
local t0,i,shot=nil,0,true;return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n+9;if n<t0 then return end
 if shot then i=i+1;local e=L[i];if not e then print('TRY over');t0=1e18 return end;core.sendGlobalEvent('OpAt',{e[2],e[3],e[4]+40,e[5]});t0=n+4.5;shot=false else print('TRY PICTURE '..L[i][1]);t0=n+.8;shot=true end end}}
