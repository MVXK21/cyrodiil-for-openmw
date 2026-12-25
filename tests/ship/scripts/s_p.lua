local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local t0,i=nil,1
local function g(e,a) return function() core.sendGlobalEvent(e,a) end end
local function pic(n) return function() local s='';for _,w in ipairs({'Map','Inventory','Magic','Stats'}) do s=s..' '..w..'='..tostring(I.UI.isWindowVisible(w)) end;print('TRY '..n,I.UI.getMode(),s);print('TRY PICTURE '..n) end end
local function off() I.UI.setMode() end
local function gold(w) return function() print('TRY',w,'gold',types.Actor.inventory(self):countOf('gold_001'),self.cell.name,self.position) end end
local A,B='cyp_captain_ebonheart','cyp_captain_waterfront'
local seen,asked,limit={},0,60;local function wait(id) return {id=id} end -- a slow game with many mods gets the time it needs
local S,t={},0;local function add(d,f) t=t+d;S[#S+1]={t,f} end
add(5,g('Dock'));add(4,wait(A));add(1,pic('dock'));add(.6,g('To',A));add(1,g('Friend'));add(1.5,pic('captain'));add(.5,g('Ask',{'Dialogue',A}));add(1,pic('talk'));add(.5,off);add(.3,g('Ask',{'Travel',A}));add(1,pic('fare'));add(.5,function() print('TRY CLICK 560 294 cyrodiil') end)
add(5,wait(B));add(2,gold('landed'));add(.1,pic('landed'));add(1,g('To',B));add(2,pic('captain2'));add(.3,g('Ask',{'Dialogue',B}));add(1,pic('talk2'));add(.5,off);add(.5,function() I.UI.setMode('Interface') end);add(1,pic('map'));add(.5,off);add(.3,g('Ask',{'Travel',B}));add(1,pic('fare2'));add(.5,function() print('TRY CLICK 560 294 morrowind') end)
add(9,gold('back'));add(.1,pic('back'));add(.6,function() I.UI.setMode('Interface') end);add(1,pic('oldmap'));add(.6,function() print('TRY over') end)
return{engineHandlers={onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local w=S[i][2];if type(w)=='table' then if not seen[w.id] and limit>0 then if n-asked>1 then asked=n;limit=limit-1;core.sendGlobalEvent('Is',w.id) end;t0=n-S[i][1]-.001;return end;S[i][2]=function() end end;local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end},
 eventHandlers={Here=function(id) seen[id]=true end,Open=function(a) if a[2] then I.UI.setMode(a[1],{target=a[2]}) else print('TRY BAD nobody to ask') end end}}
