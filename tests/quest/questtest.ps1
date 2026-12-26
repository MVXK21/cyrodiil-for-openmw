# Plays the example quest: starts OpenMW in its own test profile, clicks the topic when the test script asks for it, takes pictures.
# From the project folder: powershell -File tests/quest/questtest.ps1 [-x 975 -y 590,590,590]   (where the topic is each time, in window pixels)
param($x=975,[int[]]$y=@(590,590,590),$secs=85)
$root=(Resolve-Path "$PSScriptRoot/../..").Path.Replace('\','/');$d="$root/tests/_run/quest";Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue;New-Item -ItemType Directory -Force "$d/user"|Out-Null
(Get-Content "$root/profile/settings.cfg") -replace '^resolution x.*','resolution x = 1280' -replace '^resolution y.*','resolution y = 720'|Set-Content "$d/settings.cfg"
$c=(Get-Content "$root/profile/openmw.cfg" -Encoding UTF8) -replace '^user-data=.*',"user-data=`"$d/user`"" -replace '^data=.*/testtools"$',"data=`"$root/examples/quest`"`ndata=`"$root/tests/quest`"" -replace '^content=tour.omwscripts',"content=CyrodiilExampleQuest.omwaddon`ncontent=CyrodiilExampleQuest.omwscripts`ncontent=quest.omwscripts"
[IO.File]::WriteAllText("$d/openmw.cfg",($c -join "`n")+"`n")
$exe=((Select-String -Path "$root/settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
Add-Type -AssemblyName System.Drawing
Add-Type 'using System;using System.Runtime.InteropServices;public class Q{[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);[DllImport("user32.dll")]public static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern IntPtr GetShellWindow();[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);public struct R{public int L,T,Rt,B;}}'
function Save-Picture($h,$n){$r=New-Object Q+R;[void][Q]::GetClientRect($h,[ref]$r);if($r.Rt -lt 100){return};$b=New-Object Drawing.Bitmap $r.Rt,$r.B;$g=[Drawing.Graphics]::FromImage($b);$k=$g.GetHdc();[void][Q]::PrintWindow($h,$k,3);$g.ReleaseHdc($k);$b.Save("$d/$n.png");$b.Dispose()}
$p=Start-Process $exe -ArgumentList "--config `"$d`" --skip-menu --no-grab --no-sound" -PassThru;$seen=0;$t=Get-Date
while(((Get-Date)-$t).TotalSeconds -lt $secs -and -not $p.HasExited){Start-Sleep -Milliseconds 400;$p.Refresh()
 $l=@(Select-String -Path "$d/openmw.log" -Pattern 'QUEST CLICK' -ErrorAction SilentlyContinue)
 if($l.Count -gt $seen){$seen=$l.Count;$h=$p.MainWindowHandle;Save-Picture $h "$seen-before"
  if([Q]::GetForegroundWindow() -eq $h){[void][Q]::SetForegroundWindow([Q]::GetShellWindow());Start-Sleep -Milliseconds 300} # with the focus, the game follows the real pointer and misses these clicks
  if($x -and $seen -le 3){$at=[IntPtr](($y[$seen-1] -shl 16)-bor $x)
   foreach($try in 1..8){ # the real pointer can get in the way, so click until the journal reacts
    $n=[int]$at+($try%2)*2 # in bursts: Windows notices at once that the real pointer is elsewhere
    foreach($m in @(0x200,0,(300*65536+300)),@(0x200,0,$n),@(0x201,1,$n)){[void][Q]::PostMessage($h,$m[0],[IntPtr]$m[1],[IntPtr]$m[2])}
    Start-Sleep -Milliseconds 120;foreach($m in @(0x200,1,($n+1)),@(0x202,0,($n+1))){[void][Q]::PostMessage($h,$m[0],[IntPtr]$m[1],[IntPtr]$m[2])}
    Start-Sleep -Milliseconds 200;if(@(Select-String -Path "$d/openmw.log" -Pattern 'QUEST JOURNAL').Count -ge $seen){break}}
   Start-Sleep -Milliseconds 300;Save-Picture $h "$seen-after"}}
 if(Select-String -Path "$d/openmw.log" -Pattern 'QUEST over' -Quiet -ErrorAction SilentlyContinue){break}}
"exited=$($p.HasExited)";if(-not $p.HasExited){Stop-Process -Id $p.Id}
Select-String -Path "$d/openmw.log" -Pattern 'QUEST|CyrodiilExample|cyrodiil_example| E\]'|Select-Object -First 80|ForEach-Object{$_.Line}
