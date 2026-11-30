<#
.SYNOPSIS
  Lấy mẫu tài nguyên của một process (theo PID hoặc theo cổng TCP đang LISTEN) mỗi N giây ra CSV.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File monitor_process.ps1 -Port 3000 -IntervalSec 1 -DurationSec 120 -Out backend.csv
  powershell -NoProfile -ExecutionPolicy Bypass -File monitor_process.ps1 -ProcessId 1234 -Out p.csv   # chạy đến khi process dừng

.NOTES
  Cột: timestamp (ISO, giờ máy), elapsed_s, pid, process, cpu_pct (% của MỘT logical CPU, tính từ chênh lệch
  TotalProcessorTime giữa hai mẫu; có thể > 100), cpu_pct_machine (= cpu_pct / số logical CPU),
  working_set_mb, private_mb, handles, threads.
  Dừng khi hết DurationSec (0 = không giới hạn) hoặc khi process biến mất (dòng cuối ghi trạng thái ở stderr).
  Exit code: 0 bình thường; 2 không tìm thấy process lúc bắt đầu.
#>
param(
    [int]$ProcessId = 0,
    [int]$Port = 0,
    [double]$IntervalSec = 1,
    [int]$DurationSec = 0,
    [Parameter(Mandatory = $true)][string]$Out
)
$ErrorActionPreference = 'Stop'

if ($ProcessId -le 0 -and $Port -gt 0) {
    $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $conn) { [Console]::Error.WriteLine("error: no process LISTENING on port $Port"); exit 2 }
    $ProcessId = [int]$conn.OwningProcess
}
if ($ProcessId -le 0) { [Console]::Error.WriteLine('error: pass -ProcessId or -Port'); exit 2 }
$p = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
if (-not $p) { [Console]::Error.WriteLine("error: process $ProcessId not found"); exit 2 }

$cpus = [Environment]::ProcessorCount
$dir = Split-Path -Parent ([IO.Path]::GetFullPath($Out))
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
$writer = New-Object IO.StreamWriter([IO.Path]::GetFullPath($Out), $false, (New-Object Text.UTF8Encoding($false)))
$writer.WriteLine('timestamp,elapsed_s,pid,process,cpu_pct,cpu_pct_machine,working_set_mb,private_mb,handles,threads')
$sw = [Diagnostics.Stopwatch]::StartNew()
$prevCpu = $p.TotalProcessorTime.TotalMilliseconds
$prevT = $sw.Elapsed.TotalMilliseconds
$name = $p.ProcessName
$samples = 0
$reason = 'duration reached'
[Console]::Error.WriteLine("monitoring pid $ProcessId ($name) every $IntervalSec s -> $Out")
try {
    while ($true) {
        Start-Sleep -Milliseconds ([int]($IntervalSec * 1000))
        $p = Get-Process -Id $ProcessId -ErrorAction SilentlyContinue
        if (-not $p) { $reason = 'process exited'; break }
        $p.Refresh()
        $nowT = $sw.Elapsed.TotalMilliseconds
        $cpuMs = $p.TotalProcessorTime.TotalMilliseconds
        $cpuPct = if ($nowT -gt $prevT) { 100 * ($cpuMs - $prevCpu) / ($nowT - $prevT) } else { 0 }
        $prevCpu = $cpuMs; $prevT = $nowT
        $line = '{0},{1},{2},{3},{4},{5},{6},{7},{8},{9}' -f (Get-Date).ToString('o'),
            [math]::Round($nowT / 1000, 2), $ProcessId, $name,
            [math]::Round($cpuPct, 1), [math]::Round($cpuPct / $cpus, 2),
            [math]::Round($p.WorkingSet64 / 1MB, 2), [math]::Round($p.PrivateMemorySize64 / 1MB, 2),
            $p.HandleCount, $p.Threads.Count
        $writer.WriteLine($line); $writer.Flush(); $samples++
        if ($DurationSec -gt 0 -and $sw.Elapsed.TotalSeconds -ge $DurationSec) { break }
    }
} finally {
    $writer.Close()
}
[Console]::Error.WriteLine("stopped: $reason; samples=$samples")
exit 0
