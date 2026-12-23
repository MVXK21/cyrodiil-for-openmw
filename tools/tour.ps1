param($secs=50,$out="$PSScriptRoot/../shots",$every=4,$cfg="$PSScriptRoot/../profile")
$exe=((Select-String -Path "$PSScriptRoot/../settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
Add-Type -AssemblyName System.Drawing
Add-Type 'using System;using System.Runtime.InteropServices;public class W{[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);[DllImport("user32.dll")]public static extern bool IsIconic(IntPtr h);[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f);public struct R{public int L,T,Rt,B;}}'
New-Item -ItemType Directory -Force $out|Out-Null
Remove-Item "$out\t*.png","$out\sheet.png" -ErrorAction SilentlyContinue
$p=Start-Process $exe -ArgumentList "--config `"$cfg`" --skip-menu --no-grab --no-sound" -PassThru
$n=[int]($secs/$every)
foreach($i in 1..$n){Start-Sleep $every;$p.Refresh();if($p.HasExited){"exited $($p.ExitCode) at $($i*$every)s";break}
$h=$p.MainWindowHandle;if($h -ne 0){if([W]::IsIconic($h)){"$($i*$every)s was minimised, restoring in background";[void][W]::ShowWindow($h,4)};[void][W]::SetWindowPos($h,[IntPtr]1,0,0,0,0,0x13)};if($i%3 -eq 0){"$($i*$every)s title='$($p.MainWindowTitle)' handle=$h responding=$($p.Responding) cpu=$([int]$p.CPU) MB=$([int]($p.WorkingSet64/1MB))"};if($h -ne 0){$r=New-Object W+R;[void][W]::GetClientRect($h,[ref]$r);if($r.Rt -gt 600){$b=New-Object Drawing.Bitmap $r.Rt,$r.B;$g=[Drawing.Graphics]::FromImage($b);$d=$g.GetHdc();[void][W]::PrintWindow($h,$d,3);$g.ReleaseHdc($d);$b.Save("$out\t$('{0:d2}' -f $i).png")}}}
if(-not $p.HasExited){Stop-Process -Id $p.Id}
$f=Get-ChildItem "$out\t*.png"|Sort-Object Name|Select-Object -Last 12;$b=New-Object Drawing.Bitmap 1950,1464;$g=[Drawing.Graphics]::FromImage($b);$i=0
foreach($x in $f){$m=[Drawing.Image]::FromFile($x.FullName);$g.DrawImage($m,($i%3)*650,[int][math]::Floor($i/3)*366,650,366);$m.Dispose();$i++};$b.Save("$out\sheet.png")
