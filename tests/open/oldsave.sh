#!/bin/bash
# tests/open/oldsave.sh FOLDER_OF_AN_OLD_RELEASE NAME [SECONDS]   plays test NAME with the old release up to its save, then loads that save with the present build
cd "$(dirname "$0")/../.."; D=$(pwd -W); n=$2; R=tests/_run/$n; s=${3:-70}
prep(){ sed 's/^resolution x.*/resolution x = 1280/;s/^resolution y.*/resolution y = 720/' profile/settings.cfg > $R/settings.cfg
sed "s#^user-data=.*#user-data=\"$D/$R/user\"#;s#^data=\"$D/testtools\"#data=\"$D/tests/$n\"#;s#^data=\"$D/Cyrodiil\"#data=\"$1\"#;s/^content=tour.omwscripts/content=$n.omwscripts/" profile/openmw.cfg > $R/openmw.cfg
printf 'data="%s/tests/god"\ncontent=god.omwscripts\n' "$D" >> $R/openmw.cfg; }
play(){ powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/pictures.ps1 -name $n -made -secs $s "$@" 2>/dev/null | grep "GT\|TRY\|rror" | cut -c16-240; }
rm -rf $R; mkdir -p $R/user; prep "$1"; echo "== $n, old"; play
f=$(ls $R/user/saves/*/*.omwsave | head -1); cp "$f" $R/save.omwsave; prep "$D/Cyrodiil"; echo "== $n, new"; play -load "$D/$R/save.omwsave"
