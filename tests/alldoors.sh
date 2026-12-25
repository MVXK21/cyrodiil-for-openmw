#!/bin/bash
# Can the player point at every door that leads somewhere? About 22 minutes, three games at a time. Usage (Git Bash): tests/alldoors.sh [part...]   parts: 1 2 3 4 (interiors), 5 to 10 (countryside), 11 (cities)
cd "$(dirname "$0")/.."
python -B - <<'P'
import sys,json,struct;sys.path.insert(0,'tools');import tes4,config
json.dump(['%06x'%r.id for r in tes4.load(config.BUILD+'/CyrodiilWorld.esm') if r.type=='REFR' and not r.world and b'XTEL' in r.d()],open('tests/_run/inside.json','w'))
P
for k in ${@:-1 2 3 4 5 6 7 8 9 10 11}; do
 case $k in [1-4]) python -B tests/mkaim.py tests/_run/inside.json $k/4;s=115;; [5-9]|10) python -B tests/mkaim.py Tamriel $((k-4))/6;s=130;; 11) python -B tests/mkaim.py '^(?!Tamriel)';s=100;; esac
 LINES_OUT=200 tests/run.sh $s aim0 aim1 aim2 | grep "GT "|sed 's/.*GT /GT /'|cut -c1-300; done
