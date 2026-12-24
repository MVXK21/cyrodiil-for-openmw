local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types');local t0,i=nil,1
local function g(e,a) return function() core.sendGlobalEvent(e,a) end end
local function pic(n) return function() print('TRY '..n,I.UI.getMode());print('TRY PICTURE '..n) end end
local function off() I.UI.setMode() end
local function click(x,y,w) return function() print('TRY CLICK '..x..' '..y..' '..w) end end
local S,t={},0;local function add(d,f) t=t+d;S[#S+1]={t,f} end
local function show(mode,who,n) add(.4,g('Ask',{mode,who}));add(1.1,pic(n));add(.6,off) end
add(9,g('Go',{0x302f0,-20,-19,-310}));add(.1,g('Gold'));add(4,g('Count',{'cyp_fjotreid','first'}));show('Dialogue','cyp_fjotreid','smith')
add(.4,g('Ask',{'Barter','cyp_fjotreid'}));add(1,pic('goods'));add(.5,click(808,328,'x1'));add(1.2,pic('chosen'));add(.5,click(1130,619,'x2'));add(1.5,pic('bought'));add(.5,off);add(.5,g('Count',{'cyp_fjotreid','after buying'}))
show('MerchantRepair','cyp_fjotreid','repair')
add(.2,g('Empty','cyp_fjotreid'));add(.8,g('Count',{'cyp_fjotreid','emptied'}));add(.2,g('Wait',30));add(2,g('Count',{'cyp_fjotreid','a day later'}));add(.2,g('Wait',50));add(2.5,g('Count',{'cyp_fjotreid','three days later'}))
add(.3,g('Go',{0x30534,-560,-240,10}));add(4,g('Count',{'cyp_alvesuvenim','mages guild'}));show('Dialogue','cyp_alvesuvenim','mage');show('SpellBuying','cyp_agata','spells');show('Training','cyp_dagail','training');show('Dialogue','cyp_kalthar','guild')
add(.3,g('Go',{0x2c16d,275,40,-120}));add(4,g('Count',{'cyp_rindir','staffs'}));show('Barter','cyp_rindir','staffs');show('Dialogue','cyp_rindir','rindir')
add(.3,function() types.Player.sendMenuEvent(self,'TSave') end);add(3,function() types.Player.sendMenuEvent(self,'TLoad') end)
return{engineHandlers={onSave=function() return{} end,onLoad=function() t0=nil;i=1;S={{4,g('Count',{'cyp_rindir','after loading'})},{4.5,function() print('TRY over') end}} end,
 onFrame=function() local n=core.getRealTime();t0=t0 or n;while S[i] and n-t0>S[i][1] do local ok,e=pcall(S[i][2]);if not ok then print('TRY BAD',e) end;i=i+1 end end},
 eventHandlers={Open=function(a) I.UI.setMode(a[1],{target=a[2]}) end}}
