# api-performance-testing-jmeter — chụp riêng một cửa sổ bằng PrintWindow (không chụp toàn màn hình, tránh lộ nội dung khác).
# Dùng: powershell -NoProfile -ExecutionPolicy Bypass -File capture_window.ps1 -ProcessId <pid> -Out <png>
#   hoặc -Launch dxdiag -WaitSec 12 -Out <png>  (tự mở, chụp, rồi đóng)
param([int]$ProcessId = 0, [string]$Launch = '', [int]$WaitSec = 10, [Parameter(Mandatory)] [string]$Out)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class CapW { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
public struct RECT { public int L, T, R, B; } }
"@
[CapW]::SetProcessDPIAware() | Out-Null
$started = $null
if ($Launch) { $started = Start-Process $Launch -PassThru; Start-Sleep $WaitSec; $ProcessId = $started.Id }
$h = (Get-Process -Id $ProcessId).MainWindowHandle
if ($h -eq 0) { throw "Process $ProcessId has no main window" }
$r = New-Object CapW+RECT; [CapW]::GetWindowRect($h, [ref]$r) | Out-Null
$bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
[CapW]::PrintWindow($h, $hdc, 2) | Out-Null; $g.ReleaseHdc($hdc)
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
if ($started) { Stop-Process -Id $started.Id -ErrorAction SilentlyContinue }
Write-Host "saved $Out"
