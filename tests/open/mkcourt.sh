#!/bin/bash
# tests/open/mkcourt.sh writes tests/court0-3 (court3: the Emperor dies; see ct_g.lua). court0: tests/pictures.ps1 -name court0 -secs 110; court1, court2: tests/run.sh 170 court1 court2
cd "$(dirname "$0")/../.."
for k in 0 1 2 3; do d=tests/court$k; rm -rf $d; mkdir -p $d/scripts; printf 'GLOBAL: scripts/ct_g.lua\nPLAYER: scripts/ct_p.lua\nMENU: scripts/ct_m.lua\nCUSTOM: scripts/ct_n.lua\nCUSTOM: scripts/ct_k.lua\n' > $d/court$k.omwscripts; cp tests/open/ct_{g,p,m,n,k}.lua $d/scripts/; done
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
