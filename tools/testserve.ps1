# Dev-only test server: serves the game and appends POST /log bodies to a log file (used by ?test mode).
param([int]$Port = 8091, [string]$Root = (Split-Path -Parent $PSScriptRoot), [string]$Log = "$PSScriptRoot\out\browser.log", [int]$Seconds = 90)
New-Item -ItemType Directory -Force (Split-Path -Parent $Log) | Out-Null
$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
$listener.Start()
"" | Out-File $Log -Encoding utf8
$mime = @{ '.html' = 'text/html; charset=utf-8'; '.js' = 'text/javascript; charset=utf-8'; '.css' = 'text/css'; '.glb' = 'model/gltf-binary'; '.jpg' = 'image/jpeg'; '.png' = 'image/png'; '.json' = 'application/json' }
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $task = $listener.GetContextAsync()
  while (-not $task.AsyncWaitHandle.WaitOne(500)) { if ((Get-Date) -ge $end) { break } }
  if (-not $task.IsCompleted) { break }
  $ctx = $task.Result
  $req = $ctx.Request; $res = $ctx.Response
  try {
    if ($req.HttpMethod -eq 'POST') {
      $sr = New-Object IO.StreamReader($req.InputStream)
      Add-Content -Path $Log -Value $sr.ReadToEnd() -Encoding utf8
      $bytes = [Text.Encoding]::UTF8.GetBytes('ok')
    } else {
      $rel = [Uri]::UnescapeDataString($req.Url.AbsolutePath.TrimStart('/'))
      if ($rel -eq '') { $rel = 'index.html' }
      $path = Join-Path $Root $rel
      if (Test-Path $path -PathType Leaf) {
        $ext = [IO.Path]::GetExtension($path).ToLower()
        if ($mime.ContainsKey($ext)) { $res.ContentType = $mime[$ext] }
        $bytes = [IO.File]::ReadAllBytes($path)
      } else { $res.StatusCode = 404; $bytes = [Text.Encoding]::UTF8.GetBytes('nf') }
    }
    $res.ContentLength64 = $bytes.Length
    $res.OutputStream.Write($bytes, 0, $bytes.Length)
  } catch {} finally { $res.OutputStream.Close() }
}
$listener.Stop()
