# Runs a test that asks for pictures (prints 'TRY PICTURE name'). From the project folder: powershell -File tests/pictures.ps1 -name objlook
param($name,$secs=150)
$root=(Resolve-Path "$PSScriptRoot/..").Path.Replace('\','/');$d="$root/tests/_run/$name";Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue;New-Item -ItemType Directory -Force "$d/user"|Out-Null
(Get-Content "$root/profile/settings.cfg") -replace '^resolution x.*','resolution x = 1280' -replace '^resolution y.*','resolution y = 720'|Set-Content "$d/settings.cfg"
$c=(Get-Content "$root/profile/openmw.cfg" -Encoding UTF8) -replace '^user-data=.*',"user-data=`"$d/user`"" -replace '^data=.*/testtools"$',"data=`"$root/tests/$name`"" -replace '^content=tour.omwscripts',"content=$name.omwscripts"
[IO.File]::WriteAllText("$d/openmw.cfg",($c -join "`n")+"`n")
$exe=((Select-String -Path "$root/settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
Add-Type -AssemblyName System.Drawing
Add-Type 'using System;using System.Runtime.InteropServices;public class Q{[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);[DllImport("user32.dll")]public static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f);public struct R{public int L,T,Rt,B;}}'
function Save-Picture($h,$n){$r=New-Object Q+R;[void][Q]::GetClientRect($h,[ref]$r);if($r.Rt -lt 100){return};$b=New-Object Drawing.Bitmap $r.Rt,$r.B;$g=[Drawing.Graphics]::FromImage($b);$k=$g.GetHdc();[void][Q]::PrintWindow($h,$k,3);$g.ReleaseHdc($k);$b.Save("$d/$n.png");$b.Dispose()}
$p=Start-Process $exe -ArgumentList "--config `"$d`" --skip-menu --no-grab --no-sound" -PassThru;$seen=0;$t=Get-Date
while(((Get-Date)-$t).TotalSeconds -lt $secs -and -not $p.HasExited){Start-Sleep -Milliseconds 150;$p.Refresh()
 $l=@(Select-String -Path "$d/openmw.log" -Pattern 'TRY PICTURE (\w+)' -ErrorAction SilentlyContinue)
 while($l.Count -gt $seen){Start-Sleep -Milliseconds 350;Save-Picture $p.MainWindowHandle $l[$seen].Matches[0].Groups[1].Value;$seen++}
 if(Select-String -Path "$d/openmw.log" -Pattern 'TRY over' -Quiet -ErrorAction SilentlyContinue){break}}
"exited=$($p.HasExited)";if(-not $p.HasExited){Stop-Process -Id $p.Id}
Select-String -Path "$d/openmw.log" -Pattern 'TRY (?!PICT)|GT|Lua error'|Select-Object -First 200|ForEach-Object{$_.Line}
