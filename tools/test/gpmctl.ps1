param([string]$Cmd,[int]$X=0,[int]$Y=0,[string]$Text="",[string]$Out="")
Add-Type -AssemblyName System.Drawing,System.Windows.Forms
Add-Type @"
using System;using System.Runtime.InteropServices;
public class G{
[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);
[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);
[DllImport("user32.dll")]public static extern bool ClientToScreen(IntPtr h,ref P p);
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool SetCursorPos(int x,int y);
[DllImport("user32.dll")]public static extern void mouse_event(int f,int x,int y,int d,int e);
[StructLayout(LayoutKind.Sequential)]public struct R{public int l,t,r,b;}
[StructLayout(LayoutKind.Sequential)]public struct P{public int x,y;}}
"@
$w=Get-Process | Where-Object { $_.MainWindowTitle -eq 'Grand Prix Manager' } | Select -First 1
if(-not $w){ "NOWINDOW"; $t=Get-Process otvdm* -EA SilentlyContinue | Select Id,MainWindowTitle; $t | Out-String; exit }
$h=$w.MainWindowHandle
$c=New-Object G+R; [G]::GetClientRect($h,[ref]$c)|Out-Null
$o=New-Object G+P; [G]::ClientToScreen($h,[ref]$o)|Out-Null
switch($Cmd){
 'shot' { $b=New-Object Drawing.Bitmap $c.r,$c.b; $g=[Drawing.Graphics]::FromImage($b); $g.CopyFromScreen($o.x,$o.y,0,0,$b.Size); $b.Save($Out); "saved $($c.r)x$($c.b) pid $($w.Id)" }
 'click' { [G]::SetForegroundWindow($h)|Out-Null; Start-Sleep -Milliseconds 150; [G]::SetCursorPos($o.x+$X,$o.y+$Y)|Out-Null; Start-Sleep -Milliseconds 120; [G]::mouse_event(2,0,0,0,0); Start-Sleep -Milliseconds 80; [G]::mouse_event(4,0,0,0,0); "clicked $X,$Y" }
 'rawkeys' { [Windows.Forms.SendKeys]::SendWait($Text); "rawkeys $Text" }
 'keys' { [G]::SetForegroundWindow($h)|Out-Null; Start-Sleep -Milliseconds 150; [Windows.Forms.SendKeys]::SendWait($Text); "keys $Text" }
 'kill' { Stop-Process -Id $w.Id -Force; "killed $($w.Id)" }
}

