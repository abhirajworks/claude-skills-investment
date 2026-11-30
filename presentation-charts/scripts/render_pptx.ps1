# Render every slide of a .pptx to PNG (1600x1200) with PowerPoint COM.
# Usage: powershell -ExecutionPolicy Bypass -File render_pptx.ps1 -Pptx C:\path\in.pptx -OutDir C:\path\out [-Keep]
# NOTE (round 2): the charting add-in shows a modal "Welcome to the original charting tool" dialog on some Presentations.Open calls,
# which blocks COM until someone presses Cancel (licence prompt: a human decision, never auto-clicked). Render many slides per
# open (rebuild.rebuild_deck) so it appears at most once per batch. CO_E_SERVER_EXEC_FAILURE right after a Quit is transient: retry.
param([Parameter(Mandatory=$true)][string]$Pptx, [Parameter(Mandatory=$true)][string]$OutDir, [int]$Width=1600, [int]$Height=1200, [switch]$Keep)
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = $null
for ($k = 0; $k -lt 6 -and $app -eq $null; $k++) {
  try { $app = New-Object -ComObject PowerPoint.Application } catch { Start-Sleep -Seconds 3 }
}
if ($app -eq $null) { Write-Error "PowerPoint COM unavailable"; exit 2 }
try {
  $pres = $app.Presentations.Open($Pptx, -1, 0, 0)
  $i = 0
  foreach ($s in $pres.Slides) { $i++; $s.Export((Join-Path $OutDir ("slide{0:D3}.png" -f $i)), "PNG", $Width, $Height) }
  $pres.Close()
  Write-Output "rendered $i slides to $OutDir"
} finally {
  # never close what we did not open: quit only when no other presentation is open
  if (-not $Keep -and $app.Presentations.Count -eq 0) { $app.Quit() | Out-Null }
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
