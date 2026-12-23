# Runs the pilot until a Fatal Error dialog appears and prints its text.
param($secs=25)
$exe=((Select-String -Path "$PSScriptRoot/../settings.ini" -Pattern '^openmw\s*=\s*(.+)$').Matches[0].Groups[1].Value.Trim())+'/openmw.exe'
Add-Type 'using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;public class D{public delegate bool E(IntPtr h,IntPtr l);[DllImport("user32.dll")]public static extern bool EnumChildWindows(IntPtr p,E e,IntPtr l);[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);public static string Text(IntPtr p){var o=new List<string>();EnumChildWindows(p,(h,l)=>{var s=new StringBuilder(4000);GetWindowText(h,s,4000);o.Add(s.ToString());return true;},IntPtr.Zero);return string.Join(" | ",o);}}'
$p=Start-Process $exe -ArgumentList "--config `"$PSScriptRoot/../profile`" --skip-menu --no-grab --no-sound" -PassThru
foreach($i in 1..$secs){Start-Sleep 1;$p.Refresh();if($p.HasExited){"exited $($p.ExitCode)";break};if($p.MainWindowTitle -match 'Error'){"$i s: "+[D]::Text($p.MainWindowHandle);break}}
if(-not $p.HasExited){Stop-Process -Id $p.Id}
