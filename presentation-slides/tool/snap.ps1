# Export one slide of many decks to PNG in one PowerPoint session. Fast previews.
# Usage: powershell -NoProfile -File snap.ps1 -List "C:\list.txt" [-Slide 2] [-Width 2000]
# list.txt: one line per deck, "<pptx path>|<png path>".
param([Parameter(Mandatory = $true)][string]$List, [int]$Slide = 2, [int]$Width = 2000)
$ErrorActionPreference = "Continue"
$app = New-Object -ComObject PowerPoint.Application
$ok = 0; $bad = 0
foreach ($line in Get-Content $List) {
    if (-not $line.Trim()) { continue }
    $p = $line.Split("|")
    try {
        $d = $app.Presentations.Open($p[0], $true, $false, $false)
        $n = [Math]::Min($Slide, $d.Slides.Count)
        $h = [int]($Width * $d.PageSetup.SlideHeight / $d.PageSetup.SlideWidth)
        $d.Slides.Item($n).Export($p[1], "PNG", $Width, $h)
        $d.Close()
        $ok++
    } catch {
        Write-Output "FAILED $($p[0]): $($_.Exception.Message)"
        $bad++
    }
}
[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
Write-Output "snapped $ok, failed $bad"
