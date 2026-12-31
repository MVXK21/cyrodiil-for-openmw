local P={-81024,4480,5864}
local core=require('openmw.core');local I=require('openmw.interfaces');local types=require('openmw.types');local t,i,due,who=-7,0,0,nil;local L={}
for n,k in ipairs({'traveler','trader','pilgrim','farmer','mage','sellsword','patrol'}) do for m,h in ipairs({'Skingrad','Leyawiin','Bruma'}) do L[#L+1]={k,h} end end;local phase=0
return{eventHandlers={TtAt=function(d) who=d end,DialogueResponse=function(d) local r=core.dialogue[d.type] and core.dialogue[d.type].records[d.recordId];local x='';if r then for _,q in ipairs(r.infos) do if q.id==d.infoId then x=q.text end end end;print(('TRY %s of %s, %s (%s): %s'):format(who[2],who[3],types.NPC.record(who[1]).name,d.recordId,x)) end,
 UiModeChanged=function(d) if d.newMode=='Barter' then print('TRY barter window open') end end},
engineHandlers={onFrame=function() t=t+math.min(core.getRealFrameDuration(),.1);if t<due then return end
 if phase==0 then i=i+1;if i>#L then print('TRY over');due=1e9 return end;I.UI.setMode();who=nil;if i==1 then core.sendGlobalEvent('OpAt',{P[1],P[2],P[3],0});due=t+7;phase=.5 else core.sendGlobalEvent('TtNext',L[i]);due=t+.6;phase=1 end
 elseif phase==.5 then core.sendGlobalEvent('TtNext',L[i]);due=t+.8;phase=1
 elseif phase==1 then if who then I.UI.setMode('Dialogue',{target=who[1]}) end;due=t+.5;phase=2
 else if who and who[2]=='trader' then I.UI.setMode('Barter',{target=who[1]});print('TRY PICTURE barter'..i);due=t+1 elseif i%5==1 then print('TRY PICTURE talk'..i);due=t+.8 else due=t+.1 end;phase=0 end end}}
