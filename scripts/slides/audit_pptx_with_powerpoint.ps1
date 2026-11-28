param(
    [Parameter(Mandatory = $true)]
    [string]$InputPptx,
    [Parameter(Mandatory = $true)]
    [string]$OutputPdf,
    [Parameter(Mandatory = $true)]
    [string]$OutputJson
)

$ErrorActionPreference = "Stop"

$inputPath = (Resolve-Path -LiteralPath $InputPptx).Path
$pdfPath = [System.IO.Path]::GetFullPath($OutputPdf)
$jsonPath = [System.IO.Path]::GetFullPath($OutputJson)
foreach ($path in @($pdfPath, $jsonPath)) {
    $dir = Split-Path -Parent $path
    if (-not (Test-Path -LiteralPath $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

function Get-ShapeRecords {
    param([object]$Shapes)
    $records = @()
    foreach ($shape in $Shapes) {
        $text = ""
        try {
            if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
                $text = [string]$shape.TextFrame.TextRange.Text
            }
        } catch {}

        $record = [ordered]@{
            name = [string]$shape.Name
            type = [int]$shape.Type
            left = [math]::Round([double]$shape.Left, 2)
            top = [math]::Round([double]$shape.Top, 2)
            width = [math]::Round([double]$shape.Width, 2)
            height = [math]::Round([double]$shape.Height, 2)
            text = $text.Trim()
        }
        $records += [pscustomobject]$record

        try {
            if ($shape.Type -eq 6) {
                $records += Get-ShapeRecords -Shapes $shape.GroupItems
            }
        } catch {}
    }
    return $records
}

$powerPoint = $null
$presentation = $null
try {
    $powerPoint = New-Object -ComObject PowerPoint.Application
    $presentation = $powerPoint.Presentations.Open($inputPath, $true, $false, $false)
    $presentation.SaveAs($pdfPath, 32)

    $slides = @()
    foreach ($slide in $presentation.Slides) {
        $notes = @()
        try {
            foreach ($shape in $slide.NotesPage.Shapes) {
                if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
                    $value = [string]$shape.TextFrame.TextRange.Text
                    if (-not [string]::IsNullOrWhiteSpace($value)) {
                        $notes += $value.Trim()
                    }
                }
            }
        } catch {}

        $transition = $null
        try { $transition = [int]$slide.SlideShowTransition.EntryEffect } catch {}
        $animationCount = 0
        try { $animationCount = [int]$slide.TimeLine.MainSequence.Count } catch {}

        $slides += [pscustomobject][ordered]@{
            index = [int]$slide.SlideIndex
            name = [string]$slide.Name
            hidden = [bool]$slide.SlideShowTransition.Hidden
            transition_effect = $transition
            animation_count = $animationCount
            shapes = @(Get-ShapeRecords -Shapes $slide.Shapes)
            notes = $notes
        }
    }

    $payload = [pscustomobject][ordered]@{
        input = $inputPath
        slide_count = [int]$presentation.Slides.Count
        slide_width = [double]$presentation.PageSetup.SlideWidth
        slide_height = [double]$presentation.PageSetup.SlideHeight
        slides = $slides
    }
    $payload | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $jsonPath -Encoding UTF8
}
finally {
    if ($null -ne $presentation) {
        $presentation.Close()
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
        $presentation = $null
    }
    if ($null -ne $powerPoint) {
        $powerPoint.Quit()
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($powerPoint)
        $powerPoint = $null
    }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}

Get-Item -LiteralPath $pdfPath, $jsonPath | Select-Object FullName, Length, LastWriteTime
