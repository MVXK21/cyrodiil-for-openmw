-- pictures at street level in the open cities, four in each
local core=require('openmw.core');local I=require('openmw.interfaces');local L={
{'Anvil0',-184176,-28576,350,-2.00},
{'Anvil1',-196138,-31430,456,1.46},
{'Anvil2',-189009,-34224,250,0.13},
{'Anvil3',-190126,-28346,342,2.53},
{'Skingrad0',-64074,2288,6652,-1.01},
{'Skingrad1',-70511,9036,6650,2.61},
{'Skingrad2',-71874,349,6712,0.72},
{'Skingrad3',-64710,8495,6653,-2.42},
{'Arboretum0',28584,55996,3697,1.28},
{'Arboretum1',35073,59416,3618,-2.26},
{'Arboretum2',33361,54942,3578,-0.49},
{'Arboretum3',30987,59044,3679,2.58},
{'Temple0',23728,55149,3546,0.46},
{'Temple1',24148,60346,3612,2.88},
{'Temple2',28768,56004,3665,-1.19},
{'Temple3',25917,57824,3592,-1.85},
{'Palace0',24388,63415,3471,1.57},
{'Palace1',32934,63438,3471,-1.58},
{'Palace2',28285,67357,3282,-3.07},
{'Palace3',26560,59802,3447,0.38},
{'AnvilCastle1',-186665,-38802,550,-2.66},
{'AnvilCastle2',-187405,-39340,606,1.51},
{'AnvilCastle3',-186709,-39014,552,-2.50},
}
local t0,i,shot=nil,0,true;return{engineHandlers={onFrame=function() if I.UI.getMode() then I.UI.setMode() end;local n=core.getRealTime();t0=t0 or n+9;if n<t0 then return end
 if shot then i=i+1;local e=L[i];if not e then print('TRY over');t0=1e18 return end;core.sendGlobalEvent('OpAt',{e[2],e[3],e[4]+40,e[5]});t0=n+4.5;shot=false else print('TRY PICTURE '..L[i][1]);t0=n+.8;shot=true end end}}
