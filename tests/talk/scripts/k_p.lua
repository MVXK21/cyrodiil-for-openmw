local core=require('openmw.core');local self=require('openmw.self');local I=require('openmw.interfaces');local types=require('openmw.types')
local CITY={'Chapel','Camp','Leyawiin','Bruma','Cheydinhal','Skingrad','Chorrol','IC','Kvatch','Quay'};local folk,due,step,ci,n,mine,others=nil,9,'go',0,0,0,0
local CLICK={{'topic1',985,470},{'topic2',985,494},{'topic3',985,518},{'topic4',985,542},{'topic5',985,566},{'topic6',985,590}};local k=0
local function text(d) local r=core.dialogue[d.type].records[d.recordId];for _,i in ipairs(r.infos) do if i.id==d.infoId then return i.text,r.name end end end
local function frame()
  local t=core.getRealTime();T0=T0 or t;t=t-T0;if t<due then return end
  if step=='go' then ci=ci+1;if not CITY[ci] then step='end' return end;core.sendGlobalEvent('City',CITY[ci]);step='who';due=t+6
  elseif step=='who' then folk=nil;core.sendGlobalEvent('Who');step='talk';due=t+.5;n=0
  elseif step=='talk' then n=n+1;local a=folk and folk[n];I.UI.setMode()
    if CITY[ci]=='Quay' then for _,x in ipairs(folk or {}) do if x.recordId=='cyp_captain_waterfront' then a=x end end end
    if not a or n>(CITY[ci]=='Quay' and 1 or 14) then if CITY[ci]=='Quay' then step='end' else step='go' end;due=t+.2 return end
    I.UI.setMode('Dialogue',{target=a});due=t+.25
    if ci==1 and n==1 then step='click';due=t+1;print('TRY PICTURE greeting') end
    if CITY[ci]=='Quay' then print('TRY PICTURE captain');due=t+1 end
  elseif step=='click' then k=k+1;local c=CLICK[k];if not c then step='talk';due=t+2;print('TRY PICTURE talked') return end;WANT=c[1];print('TRY CLICK '..c[2]..' '..c[3]..' '..c[1]);due=t+4
  elseif step=='end' then step='x';print('TRY sum ours',mine,'others',others);print('TRY over') end
end
return{engineHandlers={onFrame=function() local ok,e=pcall(frame);if not ok then print('TRY BAD',e);due=due+1 end end},eventHandlers={Folk=function(l) folk=l;print('TRY',CITY[ci],'people',#l) end,
 DialogueResponse=function(d) local x,name=text(d);if d.type=='topic' then if WANT then print('TRY DONE '..WANT);WANT=nil end;print('TRY topic',name,x) else local ours=d.recordId:lower():find('greeting 7');if ours then mine=mine+1 else others=others+1 end
   print('TRY greeting',ci and CITY[ci],types.NPC.record(d.actor).name,'|',x) end end}}
