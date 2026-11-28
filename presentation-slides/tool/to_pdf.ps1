# Export a .pptx to PDF with PowerPoint, so check_deck.py can measure what a reader really sees.
param([Parameter(Mandatory = $true)][string]$Pptx, [Parameter(Mandatory = $true)][string]$Pdf)
$Pptx = (Resolve-Path $Pptx).Path
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($Pptx, $true, $false, $false)
    $pres.SaveAs($Pdf, 32)
    $pres.Close()
} finally { $app.Quit() }
$Pdf
