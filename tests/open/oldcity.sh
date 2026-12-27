#!/bin/bash
# tests/open/oldcity.sh FOLDER_OF_AN_OLD_RELEASE   makes a save in Chorrol with it, then loads that save with the present build
cd "$(dirname "$0")/../.."; D=$(pwd -W); R=tests/_run/oldcity
prep(){ sed 's/^resolution x.*/resolution x = 1280/;s/^resolution y.*/resolution y = 720/' profile/settings.cfg > $R/settings.cfg
sed "s#^user-data=.*#user-data=\"$D/$R/user\"#;s#^data=\"$D/testtools\"#data=\"$D/tests/oldcity\"#;s#^data=\"$D/Cyrodiil\"#data=\"$1\"#;s/^content=tour.omwscripts/content=oldcity.omwscripts/" profile/openmw.cfg > $R/openmw.cfg
printf 'data="%s/tests/god"\ncontent=god.omwscripts\n' "$D" >> $R/openmw.cfg; }
rm -rf $R; mkdir -p $R/user; prep "$1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/pictures.ps1 -name oldcity -made -secs 90 2>/dev/null | grep "TRY\|rror"
s=$(ls $R/user/saves/*/*.omwsave | head -1); cp "$s" $R/save.omwsave; prep "$D/Cyrodiil"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/pictures.ps1 -name oldcity -made -load "$D/$R/save.omwsave" -secs 90 2>/dev/null | grep "TRY\|rror"; grep -a "CYP" $R/openmw.log | cut -c1-200
