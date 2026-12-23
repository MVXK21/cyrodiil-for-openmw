param([string[]]$dirs,$secs=40)
$exe=((Select-String -Path "$PSScriptRoot/../settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
$ps=@{};foreach($d in $dirs){$ps[$d]=Start-Process $exe -ArgumentList "--config `"$d`" --skip-menu --no-grab --no-sound" -PassThru;Start-Sleep 1}
Start-Sleep $secs
foreach($d in $dirs){$p=$ps[$d];$p.Refresh();"$(Split-Path $d -Leaf): exited=$($p.HasExited) title=$($p.MainWindowTitle) crashdump=$(Test-Path "$d\openmw-crash.dmp")";if(-not $p.HasExited){Stop-Process -Id $p.Id}}
