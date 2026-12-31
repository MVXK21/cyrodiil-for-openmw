# Walks through the arches in copies of the big list, one after the other: pacelist.ps1 NAME... (folders made by tests/modlist.py, with save.omwsave in them)
$root=(Resolve-Path "$PSScriptRoot/../..").Path.Replace('\','/')
foreach($n in $args){"== $n $(Get-Date -Format T)";& "$root/tests/pictures.ps1" -name $n -made -secs 560 -load "$root/tests/_run/$n/save.omwsave" 2>$null|Select-String 'PACE|exited|scripts/cyrodiil.*rror'|ForEach-Object{$_.Line -replace '^.*TRY ',''}}
