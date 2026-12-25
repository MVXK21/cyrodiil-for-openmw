#!/bin/bash
# Usage (Git Bash): tests/run.sh SECONDS NAME [NAME...]   e.g. tests/run.sh 45 hop in
# Runs each test in its own throwaway profile, in parallel (keep to 3 or fewer), then prints its log lines.
cd "$(dirname "$0")/.."; D=$(pwd -W); secs=$1; shift; T="$D/tests"; dirs=""
for n in "$@"; do d="$T/_run/$n"; rm -rf "$d"; mkdir -p "$d/user"
 sed 's/= 1600/= 640/;s/= 900/= 360/' profile/settings.cfg > "$d/settings.cfg"
 a=$(basename "$(ls tests/$n/*.omwaddon 2>/dev/null)" 2>/dev/null)
 c=$(basename "$(ls tests/$n/*.omwscripts)")
 sed "s#^user-data=.*#user-data=\"$d/user\"#; s#^data=\"$D/testtools\"#data=\"$T/$n\"#; s/^content=tour.omwscripts/${a:+content=$a\n}content=$c/" profile/openmw.cfg > "$d/openmw.cfg"
 printf 'data="%s/god"\ncontent=god.omwscripts\n' "$T" >> "$d/openmw.cfg"
 dirs="$dirs,'$d'"; done
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& tools/variants.ps1 -secs $secs -dirs ${dirs:1}"
for n in "$@"; do echo "== $n"; grep -aE "COC|RAY|GT|HOP|INT|WX|FN|CYP" "$T/_run/$n/openmw.log" | cut -c16-240 | tail -${LINES_OUT:-30}; done
