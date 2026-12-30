$ErrorActionPreference = "Stop"
$dir = (Resolve-Path "$PSScriptRoot/../artifacts/v0.3.2/documents").Path
if ($env:BA_QA_OUTPUT) { $dir = (Resolve-Path "$env:BA_QA_OUTPUT/documents").Path }
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    foreach ($file in Get-ChildItem -LiteralPath $dir -Filter '*.docx') {
        if ($file.Name.StartsWith('~')) {continue}
        $pdf = [IO.Path]::ChangeExtension($file.FullName,'pdf')
        if ((Test-Path -LiteralPath $pdf) -and (Get-Item -LiteralPath $pdf).LastWriteTime -gt $file.LastWriteTime) {continue}
        $doc = $word.Documents.Open($file.FullName,$false,$true,$false)
        try {
            $doc.ExportAsFixedFormat([IO.Path]::ChangeExtension($file.FullName,'pdf'),17)
            Write-Output "$($file.Name) $($doc.ComputeStatistics(2))"
        } finally { $doc.Close(0) }
    }
} finally { $word.Quit() }
