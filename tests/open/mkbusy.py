"""Do people who pursue the player, fight with them or walk with them stay awake when the player is round a corner in the Imperial City (crowd.lua)? python tests/open/mkbusy.py writes tests/busy:
the player stands before a passage, then far beyond it, and notes who rests there. Back again, three of those get such a task, and once more beyond it nobody of these three may rest. tests/pictures.ps1 -name busy -secs 60; with a save of 0.7.4: tests/open/oldsave.sh FOLDER busy"""
import os,shutil
d='tests/busy';shutil.rmtree(d,ignore_errors=True);os.makedirs(d+'/scripts')
open(d+'/busy.omwscripts','w').write('GLOBAL: scripts/og_g.lua\nGLOBAL: scripts/bz_g.lua\nPLAYER: scripts/bz_p.lua\nCUSTOM: scripts/bz_n.lua\nMENU: scripts/ct_m.lua\n')
for f in('og_g','ct_m'):shutil.copy('tests/open/%s.lua'%f,d+'/scripts/')
open(d+'/scripts/bz_n.lua','w').write("""local self=require('openmw.self');local I=require('openmw.interfaces');local d
return{engineHandlers={onInit=function(x) d=x end,onUpdate=function() if d then I.AI.startPackage({type=d.what,target=d.who,cancelOther=true});d=nil end end},eventHandlers={BzTell=function(w) local l={};I.AI.forEachPackage(function(p) l[#l+1]=p.type end);print(('GT %s: %s has the tasks %s'):format(w,self.recordId,table.concat(l,' '))) end}}
""")
open(d+'/scripts/bz_g.lua','w').write("""local world=require('openmw.world');local types=require('openmw.types');local S={busy={},idle={}}
return{engineHandlers={onSave=function() return S end,onLoad=function(d) S=d or S end,onUpdate=function() local p=world.players[1];if p and types.Player.getCrimeLevel(p)<900 then types.Player.setCrimeLevel(p,900) end end},eventHandlers={BzNote=function() local p=world.players[1];S.all={};for _,a in ipairs(world.activeActors) do if a.type==types.NPC and a.enabled and a.recordId:find('^cyp_') and not a.recordId:find('^cyp_trav') and not types.Actor.isDead(a) and (a.position-p.position):length()<1400 then S.all[#S.all+1]=a end end end,
BzRest=function() S.rest={};for _,a in ipairs(S.all) do if not a.enabled then S.rest[a.id]=true end end end,
BzPick=function()
 local p=world.players[1];local L={};for _,a in ipairs(S.all) do if S.rest[a.id] and a.enabled then L[#L+1]=a end end
 table.sort(L,function(a,b) return (a.position-p.position):length()<(b.position-p.position):length() end);print('GT people here '..#L)
 for i,a in ipairs(L) do local w=({'Pursue','Follow','Combat'})[i];if w then S.busy[w]=a;a:addScript('scripts/bz_n.lua',{what=w,who=p}) else S.idle[#S.idle+1]=a end end end,
BzLook=function(w) local p=world.players[1];for k,a in pairs(S.busy) do print(('GT %s: %s %s is %s, %d away'):format(w,k,a.recordId,a.enabled and 'awake' or 'SWITCHED OFF',(a.position-p.position):length()));a:sendEvent('BzTell',w) end;local n=0;for _,a in ipairs(S.idle) do if not a.enabled then n=n+1 end end;print(('GT %s: of the others %d of %d rest'):format(w,n,#S.idle)) end}}
""")
open(d+'/scripts/bz_p.lua','w').write("""local core=require('openmw.core');local self=require('openmw.self');local types=require('openmw.types');local I=require('openmw.interfaces');local GATES=require('scripts.cyrodiil.cities').gates
local g;for _,e in ipairs(GATES) do local r=math.sqrt((e[1]-28672)^2+(e[2]-63424)^2);if not g and r>5200 and r<8500 then g=e end end
local dx,dy=g[3]-g[1],g[4]-g[2];local l=math.sqrt(dx*dx+dy*dy);dx,dy=dx/l,dy/l;local function G(n,a) core.sendGlobalEvent(n,a) end
local A,B={g[1]-dx*1100,g[2]-dy*1100,g[5]+60,math.atan2(dx,dy)},{g[3]+dx*2300,g[4]+dy*2300,g[6]+60,math.atan2(-dx,-dy)}
local L={{0,'OpAt',A},{4,'BzNote'},{.2,'OpAt',B},{6,'BzRest'},{.2,'OpAt',A},{2,'BzPick'},{.4,'OpAt',B},{3,'BzLook','after 3 seconds'},{4,'BzLook','after 7 seconds'},{.5,'save'},{3,'over'},{0,'load'},{1,'BzLook','loaded'},{5,'BzLook','loaded, 6 seconds later'},{1,'over'}}
local t,i,at=-7,1,0
return{engineHandlers={onSave=function() return{i=i} end,onLoad=function(d) i=d.i;while L[i-1][2]~='load' do i=i+1 end;t,at=0,0 end,onFrame=function() if I.UI.getMode() then I.UI.setMode() end;t=t+math.min(core.getRealFrameDuration(),.1)
 while L[i] and t>at+L[i][1] do local s=L[i];at=at+s[1];i=i+1;if s[2]=='over' then print('TRY over') elseif s[2]=='save' then types.Player.sendMenuEvent(self,'CtSave') elseif s[2]=='load' then else G(s[2],s[3]) end end end}}
""")
