# Dev-only: run the game headless in Firefox with ?test..., collect log + screenshots into tools/out/
param([string]$Query = 'test', [int]$Seconds = 40, [string]$Prefix = 'r')
$out = "$PSScriptRoot\out"
New-Item -ItemType Directory -Force "$out\ffprof" | Out-Null
$srv = Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\testserve.ps1`" -Seconds $($Seconds + 3)" -PassThru -WindowStyle Hidden
Start-Sleep 2
$ff = Start-Process "C:\Program Files\Mozilla Firefox\firefox.exe" -ArgumentList "-headless -no-remote -profile `"$out\ffprof`" -width 1280 -height 720 http://localhost:8091/?$Query" -PassThru
Start-Sleep $Seconds
taskkill /PID $ff.Id /T /F | Out-Null
$srv.WaitForExit(15000) | Out-Null
$k = 0
Get-Content "$out\browser.log" | ForEach-Object {
  if ($_ -match '"shot"') {
    $j = $_ | ConvertFrom-Json
    $b = $j.m -replace '^data:image/jpeg;base64,', ''
    [IO.File]::WriteAllBytes("$out\$Prefix$k.jpg", [Convert]::FromBase64String($b))
    "shot -> $out\$Prefix$k.jpg"; $k++
  } elseif ($_ -match '"status"') { $script:lastStatus = $_ } elseif ($_.Length -gt 300) { $_.Substring(0, 300) } else { $_ }
}
"last status: $script:lastStatus"
