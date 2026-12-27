#!/bin/bash
# frame rates in copies of a big mod list (made with tests/modlist.py, save.omwsave in the folder): tests/open/fpslist.sh FOLDER...
cd "$(dirname "$0")/../.."
for n in "$@"; do powershell.exe -NoProfile -ExecutionPolicy Bypass -File tests/pictures.ps1 -name $n -made -load "$(pwd -W)/tests/_run/$n/save.omwsave" -secs 420 >/dev/null 2>&1
 echo "== $n"; grep -a "TRY FPS" tests/_run/$n/openmw.log | sed 's/.*TRY FPS //'; grep -aE "cyrodiil/.*rror|CYP brought" tests/_run/$n/openmw.log | cut -c1-200 | sort | uniq -c | head -5; done
