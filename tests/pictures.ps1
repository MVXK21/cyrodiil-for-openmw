# Runs a test that asks for pictures (prints 'TRY PICTURE name') or clicks (prints 'TRY CLICK x y word'). From the project folder: powershell -File tests/pictures.ps1 -name objlook
param($name,$secs=150,[switch]$made,$load='',[switch]$sound,$openmw='') # -openmw: folder of another version;  -sound: sound goes into tests/_run/NAME/sound.wav, not to the speakers; -made: tests/_run/NAME is there already, for example from tests/modlist.py; -load: a save to start from
$root=(Resolve-Path "$PSScriptRoot/..").Path.Replace('\','/');$d="$root/tests/_run/$name";
if(-not $made){Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue;New-Item -ItemType Directory -Force "$d/user"|Out-Null
(Get-Content "$root/profile/settings.cfg") -replace '^resolution x.*','resolution x = 1280' -replace '^resolution y.*','resolution y = 720'|Set-Content "$d/settings.cfg"
$c=(Get-Content "$root/profile/openmw.cfg" -Encoding UTF8) -replace '^user-data=.*',"user-data=`"$d/user`"" -replace '^data=.*/testtools"$',"data=`"$root/tests/$name`"" -replace '^content=tour.omwscripts',"content=$name.omwscripts"
Get-ChildItem "$root/tests/$name/*.omwaddon"|ForEach-Object{$c+="content=$($_.Name)"} # a plugin of the test's own
$c+="data=`"$root/tests/god`"",'content=god.omwscripts' # nobody dies in a test
[IO.File]::WriteAllText("$d/openmw.cfg",($c -join "`n")+"`n")}
$exe=((Select-String -Path "$root/settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
if($openmw){$old=Split-Path $exe;$exe="$openmw/openmw.exe";[IO.File]::WriteAllText("$d/openmw.cfg",[IO.File]::ReadAllText("$d/openmw.cfg").Replace($old.Replace('\','/'),$openmw))}
if(-not(Test-Path "$d/openmw.cfg")){throw "$d has no openmw.cfg; the game would start with the user's own"}
Add-Type -AssemblyName System.Drawing
Add-Type 'using System;using System.Runtime.InteropServices;public class Q{[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);[DllImport("user32.dll")]public static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern IntPtr GetShellWindow();[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);public struct R{public int L,T,Rt,B;}}'
function Save-Picture($h,$n){$r=New-Object Q+R;[void][Q]::GetClientRect($h,[ref]$r);if($r.Rt -lt 100){return};$b=New-Object Drawing.Bitmap $r.Rt,$r.B;$g=[Drawing.Graphics]::FromImage($b);$k=$g.GetHdc();[void][Q]::PrintWindow($h,$k,3);$g.ReleaseHdc($k);$b.Save("$d/$n.png");$b.Dispose()}
Remove-Item "$d/openmw.log" -ErrorAction SilentlyContinue # an old one says "over" already
$more=if($load){" --load-savegame `"$load`""}else{""}
$quiet=' --no-sound';if($sound){$quiet='';"[general]`ndrivers=wave`n[wave]`nfile=$d/sound.wav`n"|Set-Content -Encoding ascii "$d/alsoft.ini";$env:ALSOFT_CONF="$d/alsoft.ini"}
$p=Start-Process $exe -ArgumentList "--config `"$d`" --skip-menu --no-grab$quiet$more" -PassThru;$seen=0;$clicks=0;$keys=0;$t=Get-Date
while(((Get-Date)-$t).TotalSeconds -lt $secs -and -not $p.HasExited){Start-Sleep -Milliseconds 150;$p.Refresh()
 $l=@(Select-String -Path "$d/openmw.log" -Pattern 'TRY PICTURE (\w+)' -ErrorAction SilentlyContinue)
 while($l.Count -gt $seen){Start-Sleep -Milliseconds 350;Save-Picture $p.MainWindowHandle $l[$seen].Matches[0].Groups[1].Value;$seen++}
 $k=@(Select-String -Path "$d/openmw.log" -Pattern 'TRY CLICK (\d+) (\d+) (\w+)' -ErrorAction SilentlyContinue)
 if($k.Count -gt $clicks){$g=$k[$clicks].Matches[0].Groups;$clicks++;$h=$p.MainWindowHandle;if([Q]::GetForegroundWindow() -eq $h){"focus taken off the game: $([Q]::SetForegroundWindow([Q]::GetShellWindow()))";Start-Sleep -Milliseconds 300} # with the focus, the game follows the real pointer and misses these clicks. In bursts until the log says 'TRY DONE word': the real pointer can get in the way
  foreach($try in 1..$(if($g[3].Value -like 'x*'){1}else{12})){ # a word with x: click once, whatever happens
   $n=[int](([int]$g[2].Value -shl 16)-bor [int]$g[1].Value)+($try%2)*2
   foreach($m in @(0x200,0,(300*65536+300)),@(0x200,0,$n),@(0x201,1,$n)){[void][Q]::PostMessage($h,$m[0],[IntPtr]$m[1],[IntPtr]$m[2])}
   Start-Sleep -Milliseconds 120;foreach($m in @(0x200,1,($n+1)),@(0x202,0,($n+1))){[void][Q]::PostMessage($h,$m[0],[IntPtr]$m[1],[IntPtr]$m[2])}
   Start-Sleep -Milliseconds 250;if(Select-String -Path "$d/openmw.log" -Pattern "TRY DONE $($g[3].Value)" -Quiet){break}}}
 $y=@(Select-String -Path "$d/openmw.log" -Pattern 'TRY KEY (\d+) (\d+)' -ErrorAction SilentlyContinue) # a real key: its number in Windows, and the one on the keyboard
 while($y.Count -gt $keys){$g=$y[$keys].Matches[0].Groups;$keys++;$n=1+([int]$g[2].Value -shl 16);[void][Q]::PostMessage($p.MainWindowHandle,0x100,[IntPtr][int]$g[1].Value,[IntPtr]$n);Start-Sleep -Milliseconds 80;[void][Q]::PostMessage($p.MainWindowHandle,0x101,[IntPtr][int]$g[1].Value,[IntPtr]([int64]$n+0xC0000000L))}
 if(Select-String -Path "$d/openmw.log" -Pattern 'TRY over','Quitting peacefully' -Quiet -ErrorAction SilentlyContinue){break}}
"exited=$($p.HasExited)";if(-not $p.HasExited){Stop-Process -Id $p.Id}
Select-String -Path "$d/openmw.log" -Pattern 'TRY (?!PICT)|GT|Lua error'|Select-Object -First 200|ForEach-Object{$_.Line}
