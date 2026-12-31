#!/bin/bash
# Do the travelers of the author's other two mods stay out of Cyrodiil? Stands west of Bravil, where roads of Morrowind's mainland have the same coordinates and heights. tests/open/mkguests.sh FOLDER, then tests/run.sh 52 guests
# "longer than 1.5 s" must be 0; "ever seen" shows that they tried.
cd "$(dirname "$0")/../.."; T="${1:?folder of the project Travelers of Morrowind}"; d=tests/guests; rm -rf $d; mkdir -p $d/scripts $d/l10n
cp -r "$T/mod/scripts/travelers" "$T/cyrodiil/mod/scripts/travelers_cyrodiil" $d/scripts/; cp -r "$T"/mod/l10n/* "$T"/cyrodiil/mod/l10n/* $d/l10n/; cp tests/open/{og_g,gu_g,gu_p}.lua tests/hop/scripts/unpause.lua $d/scripts/
{ cat "$T/mod/TravelersOfMorrowind.omwscripts" "$T/cyrodiil/mod/TravelersOfCyrodiil.omwscripts"; printf '\nGLOBAL: scripts/og_g.lua\nGLOBAL: scripts/gu_g.lua\nPLAYER: scripts/gu_p.lua\nPLAYER: scripts/unpause.lua\n'; } > $d/guests.omwscripts
