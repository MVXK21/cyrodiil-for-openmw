-- pictures at street level in the open cities, four in each
local core=require('openmw.core');local I=require('openmw.interfaces');local L={
{'Bruma0',24186,143198,26004,0.23},
{'Bruma1',27005,151720,26130,-2.76},
{'Bruma2',21412,148728,27129,2.03},
{'Bruma3',27776,146878,25632,-1.56},
{'Leyawiin0',85744,-138068,264,2.47},
{'Leyawiin1',96960,-143524,90,-1.48},
{'Leyawiin2',86196,-149910,638,0.45},
{'Leyawiin3',90072,-143077,268,-1.15},
{'University0',35662,47894,2999,1.69},
{'University1',40136,46529,2992,-1.14},
{'University2',37217,44641,3002,0.16},
{'University3',38325,49772,3008,-2.86},
{'Talos0',20181,59388,3616,0.22},
{'Talos1',20158,67466,3616,2.91},
{'Talos2',24588,63245,2209,-1.50},
{'Talos3',18981,63588,3330,1.62},
{'Arena0',36423,60814,3657,-0.09},
{'Arena1',37091,67261,3632,-2.91},
{'Arena2',33658,63621,3678,1.66},
{'Arena3',38114,63817,3609,-1.78},
{'Kvatch0',-143702,-11976,11629,-1.61},
{'Kvatch1',-144880,-15000,11470,0.23},
{'Kvatch2',-143900,-9000,11600,-3.05},
{'Chorrol0',-56398,94194,14504,-1.35},
}
local t0,i,shot=nil,0,true;return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n+9;if n<t0 then return end
 if shot then i=i+1;local e=L[i];if not e then print('TRY over');t0=1e18 return end;core.sendGlobalEvent('OpAt',{e[2],e[3],e[4]+40,e[5]});t0=n+4.5;shot=false else print('TRY PICTURE '..L[i][1]);t0=n+.8;shot=true end end}}
