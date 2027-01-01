#!/bin/bash
# tests/marksave.sh OLD_FOLDER   plays 'marksave' with the CyrodiilNPCs.omwaddon in OLD_FOLDER (from before 0.7.7), then loads its save with the present build
cd "$(dirname "$0")/.."; D=$(pwd -W); n=marksave; R=tests/_run/$n
prep(){ sed 's/= 1600/= 640/;s/= 900/= 360/' profile/settings.cfg > $R/settings.cfg
sed "s#^user-data=.*#user-data=\"$D/$R/user\"#;s#^data=\"$D/testtools\"#data=\"$D/tests/$n\"#;s/^content=tour.omwscripts/content=$n.omwscripts/" profile/openmw.cfg > $R/openmw.cfg
printf 'data="%s/tests/god"\ncontent=god.omwscripts\n' "$D" >> $R/openmw.cfg; [ -n "$1" ] && echo "data=\"$1\"" >> $R/openmw.cfg; }
play(){ powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/pictures.ps1 -name $n -made -secs 50 "$@" 2>/dev/null | grep "GT\|rror" | cut -c16-900; }
rm -rf $R; mkdir -p $R/user; prep "$(cd "$1" && pwd -W)"; echo "== old"; play
f=$(ls $R/user/saves/*/*.omwsave | head -1); cp "$f" $R/save.omwsave; prep; echo "== new"; play -load "$D/$R/save.omwsave"
