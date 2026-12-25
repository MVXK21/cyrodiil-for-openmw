local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local P=require('scripts.cyrodiil.places');local t0,i=nil,1
local function g(e,a) return function() core.sendGlobalEvent(e,a) end end
local function pic(n) return function() print('TRY '..n,I.UI.getMode());print('TRY PICTURE '..n) end end
local function click(x,y,w) return function() print('TRY CLICK '..x..' '..y..' '..w) end end
local function off() I.UI.setMode() end
local S,t={},0;local function add(d,f) t=t+d;S[#S+1]={t,f} end
local b=P.guides.cyp_jeannefrasoric;add(9,g('Go',{b.cell,b.x,b.y,b.z+5}));add(3,g('Friend'));add(1.5,g('Ask',{'Dialogue','cyp_jeannefrasoric'}));add(1,pic('head'));add(.5,off);add(.4,g('Ask',{'Dialogue','cyp_jeannefrasoric'}));add(.6,g('Ask',{'Travel','cyp_jeannefrasoric'}));add(1,pic('poor'))
add(.4,off);add(.3,g('Gold',500));add(.5,g('Ask',{'Dialogue','cyp_jeannefrasoric'}));add(.6,g('Ask',{'Travel','cyp_jeannefrasoric'}));add(1,pic('list'));add(.4,click(500,350,'LeyawiinMagesGuild'));add(9,pic('arrived'));add(.1,g('State','arrived'))
add(.5,g('Go',{0x302f4,0,0,0}));add(3.5,g('State','inn'));add(.2,g('Bed',P.inns.cyp_olav.beds[1]));add(1,pic('bedbefore'));add(.4,off);add(.3,g('Ask',{'Dialogue','cyp_olav'}));add(1,pic('keeper'));add(.4,click(419,411,'xrent'));add(1.6,pic('offer'));add(.4,click(280,491,'xyes'));add(1.6,pic('paid'));add(.5,off);add(1.2,g('State','rented'))
add(.2,g('Bed',P.inns.cyp_olav.beds[1]));add(1,pic('sleep'));add(.4,off);add(.4,g('Hours',25));add(1.5,g('State','a day later'));add(.3,g('Bed',P.inns.cyp_olav.beds[1]));add(1,pic('over'));add(.3,off);add(.4,function() print('TRY over') end)
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end},
 eventHandlers={Open=function(a) if a[1]=='Travel' then I.UI.addMode('Travel',{target=a[2]}) else I.UI.setMode(a[1],{target=a[2]}) end end,DialogueResponse=function(d) print('TRY said',d.recordId) end}}
