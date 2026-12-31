#!/bin/bash
# tests/open/mkcourt.sh writes tests/court0-3 (court3: the Emperor dies; see ct_g.lua). court0: tests/pictures.ps1 -name court0 -secs 110; court1, court2: tests/run.sh 170 court1 court2
cd "$(dirname "$0")/../.."
for k in 0 1 2 3 4 5 6 7 8 9 10; do d=tests/court$k; rm -rf $d; mkdir -p $d/scripts; printf 'GLOBAL: scripts/ct_g.lua\nPLAYER: scripts/ct_p.lua\nMENU: scripts/ct_m.lua\nCUSTOM: scripts/ct_n.lua\nCUSTOM: scripts/ct_k.lua\nCUSTOM: scripts/ct_d.lua\n' > $d/court$k.omwscripts; cp tests/open/ct_{g,p,m,n,k,d}.lua $d/scripts/; done
cat > tests/court0/scripts/ct_plan.lua <<'L'
local E={920,0,60};return{{0,'CtHour',12},{.1,'CtGo',{-1500,0,10,1.57}},{6,'CtLook','noon'},{.5,'CtPose'},{1,'CtSum'},{.2,'cam',{-1000,0,230},{920,0,-20}},{1.5,'pic','hall'},{1,'cam',{330,-250,40},{560,-60,-20}},{1.5,'pic','east'},{1,'cam',{-250,-280,40},{-520,-60,-30}},{1.5,'pic','ocato'},{1,'cam',{0,250,30},{0,560,-30}},{1.5,'pic','north'},{1,'cam',{0,-250,30},{0,-560,-30}},{1.5,'pic','south'},
{1,'cam',{560,-190,80},{900,0,60}},{1.5,'pic','throne'},{1,'cam',{845,-20,106},{900,0,99}},{1.5,'pic','face'},{1,'cam',{-430,-60,20},{-548,-58,-8}},{1.5,'pic','ocatoface'},{1,'cam',{1150,-330,260},{0,0,-60}},{1.5,'pic','behind'},{1,'cam',{800,-12,108},{900,0,95}},{1,'talk','cyp_emperoruriel'},{2,'pic','talk'},{1,'hush'},{.5,'talk','cyp_ocato'},{1.5,'hush'},{.5,'talk','cyp_council_07'},{1.5,'hush'},{1,'over'}}
L
cat > tests/court1/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',3},{.1,'CtGo',{-2100,0,10,1.57}},{4,'CtLook','night, just in'},{.5,'CtGo',{-1400,500,10,1.57}},{.5,'CtHour',7.98},{8,'CtLook','eight o clock'},{22,'CtLook','half a minute later'},{.5,'CtHour',9.98},{20,'CtLook','ten o clock'},{30,'CtLook','half a minute later'},{25,'CtLook','a minute later'},{.5,'CtHour',13.98},{12,'CtLook','two o clock'},{35,'CtLook','three quarters of a minute later'},{1,'over'}}
L
cat > tests/court2/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.5,'save'},{4,'CtHour',11.2},{1,'load'},{4,'CtLook','loaded'},{1,'CtOut'},{3,'CtHour',16},{.5,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','afternoon'},{1,'CtOut'},{3,'CtHour',22},{.5,'CtGo',{-2100,0,10,1.57}},{4,'CtLook','evening'},{1,'CtOut'},{3,'CtHour',11},{.5,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','next day'},{1,'CtHurt','cyp_council_07'},{3,'CtLook','one of them was struck'},{1,'over'}}
L
cat > tests/court3/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.5,'CtKill','cyp_emperoruriel'},{4,'CtLook','the Emperor is dead'},{1,'CtOut'},{3,'CtHour',12},{.5,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','come back'},{1,'over'}}
L
# 4: struck or fighting, then 23 and 25 hours later. 5 and 9: with a save of 0.7.4 (tests/open/oldsave.sh): struck there, dead there. 6: killed by the player, all stages. 7: by a spell of the player. 8: by a guard
cat > tests/court4/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.5,'CtStrike',{'cyp_council_07',8}},{.1,'CtStrike',{'cyp_ocato',8}},{.1,'CtDo',{'cyp_council_08','fight'}},{2,'CtLook','struck'},{12,'CtLook','a little later'},{.5,'CtOut'},{2,'CtAdvance',22.5},{1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','23 hours later'},{1,'CtOut'},{2,'CtAdvance',2},{1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','25 hours later'},{.5,'CtPose'},{1,'CtSum'},{6,'CtLook','and still'},{1,'over'}}
L
cat > tests/court5/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.5,'CtStrike',{'cyp_council_07',8}},{.5,'CtStrike',{'cyp_emperoruriel',8}},{3,'CtLook','struck'},{1,'CtOut'},{2,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','back, in the old release'},{.5,'save'},{4,'over'},{0,'load'},{5,'CtLook','loaded'},{.5,'CtPose'},{1,'CtSum'},{.2,'CtWear','cyp_emperoruriel'},{.1,'CtStage','he lives'},{1,'over'}}
L
cat > tests/court9/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.5,'CtStrike',{'cyp_emperoruriel',9999}},{3,'CtLook','dead'},{.5,'save'},{4,'over'},{0,'load'},{4,'CtLook','loaded'},{.1,'CtStage','loaded'},{4,'CtOut'},{1,'CtAdvance',25},{2,'CtStage','a day later'},{1,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','come back'},{1,'over'}}
L
cat > tests/court6/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','late morning'},{.1,'CtStage','before'},{.5,'keep'},{.1,'CtStrike',{'cyp_emperoruriel',9999}},{1,'CtStage','just now'},{4,'pic','doom'},{1,'click'},{2,'hush'},{1,'save'},{3,'load'},{4,'CtLook','loaded'},{.1,'CtStage','loaded'},{20,'CtLook','a little later'},{1,'CtOut'},{2,'CtAdvance',1},{1,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','an hour later'},{1,'CtOut'},{1,'CtAdvance',23},{2,'CtStage','a day later'},{1,'CtGo',{-2100,0,10,1.57}},{4,'CtLook','a day later'},{1,'CtOut'},{1,'CtAdvance',47},{2,'CtStage','three days, less an hour'},{.1,'CtAdvance',1.5},{2,'CtStage','three days'},{.1,'CtGo',{-1500,200,10,1.57}},{5,'CtLook','three days later'},{.5,'talk','cyp_ocato'},{2,'hush'},{.5,'talk','cyp_council_07'},{2,'hush'},{.2,'cam',{-1000,0,230},{920,0,-20}},{1.5,'pic','empty'},{1,'CtOut'},{1,'CtAdvance',49},{2,'CtStage','five days'},{.1,'CtAdvance',215},{2,'CtStage','fourteen days, less a little'},{.1,'CtAdvance',5},{2,'CtStage','fourteen days'},{1,'over'}}
L
# 10: pictures of the amulet: sitting, walking, dead
cat > tests/court10/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-900,-700,10,1.57}},{5,'cam',{832,-6,92},{880,0,82}},{1,'pic','front'},{1,'cam',{875,-50,95},{876,0,84}},{1,'pic','side'},{1,'cam',{845,40,100},{880,0,84}},{1,'pic','other'},{.1,'CtHour',19.99},{3,'near',{'cyp_emperoruriel',75,8,38}},{.1,'pic','walk1'},{.6,'near',{'cyp_emperoruriel',75,8,38}},{.1,'pic','walk2'},{.6,'near',{'cyp_emperoruriel',75,8,38,1.2}},{.1,'pic','walk3'},{.6,'near',{'cyp_emperoruriel',75,8,38,-1.2}},{.1,'pic','walk4'},{.1,'keep'},{.1,'CtStrike',{'cyp_emperoruriel',9999,'cyp_guard_imperialcity_cha_mw'}},{4,'near',{'cyp_emperoruriel',60,110}},{.1,'pic','dead'},{1,'near',{'cyp_emperoruriel',-60,60}},{.1,'pic','dead2'},{1,'near',{'cyp_emperoruriel',5,130}},{.1,'pic','dead3'},{1,'over'}}
L
cat > tests/court7/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{780,0,20,1.57}},{4,'CtLook','before'},{.1,'keep'},{.1,'spell','ct_fire'},{.6,'spell','ct_fire'},{2,'use',1},{.3,'use',0},{2.5,'use',1},{.3,'use',0},{2.5,'use',1},{.3,'use',0},{2.5,'use',1},{.3,'use',0},{2,'CtLook','after the spell'},{.1,'CtStage','after the spell'},{.1,'keep'},{5,'over'}}
L
cat > tests/court8/scripts/ct_plan.lua <<'L'
return{{0,'CtHour',11},{.1,'CtGo',{-1500,200,10,1.57}},{4,'CtLook','before'},{.1,'CtStrike',{'cyp_emperoruriel',9999,'cyp_guard_imperialcity_cha_mw'}},{2,'CtLook','killed by a guard'},{.1,'CtStage','now'},{.1,'keep'},{6,'CtStage','nobody was told'},{1,'over'}}
L
python - <<'P'
# a spell that kills by touch, for court7
import sys,struct;sys.dont_write_bytecode=True;sys.path.insert(0,'tools');import tes3
b=tes3.rec('SPEL',[('NAME',b'ct_fire\0'),('FNAM',b'Test Fire\0'),('SPDT',struct.pack('<3I',0,1,4)),('ENAM',struct.pack('<hbb5i',14,-1,-1,1,0,1,3000,3000))])
open('tests/court7/court7.omwaddon','wb').write(tes3.rec('TES3',[('HEDR',struct.pack('<fI32s256sI',1.3,0,b'',b'',1))])+b)
P
