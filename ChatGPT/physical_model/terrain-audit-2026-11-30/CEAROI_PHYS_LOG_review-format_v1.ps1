param([Parameter(Mandatory=$true)][string]$Docx,[Parameter(Mandatory=$true)][string]$Odt,[Parameter(Mandatory=$true)][string]$Pdf)
$ErrorActionPreference='Stop'
$taskWord=New-Object -ComObject Word.Application
$taskWord.Visible=$false
$taskWord.DisplayAlerts=0
try {
    $taskDocument=$taskWord.Documents.Open($Docx,$false,$false)
    # Word's installed template can contribute a title border during conversion.
    $taskDocument.Paragraphs.Item(1).Borders.Enable=0
    $taskDocument.Paragraphs.Item(1).Range.Font.Name='Arial'
    $taskDocument.Paragraphs.Item(1).Range.Font.Size=21
    $taskDocument.Paragraphs.Item(1).Range.Font.Color=0
    $taskDocument.SaveAs2($Odt,23)
    $taskDocument.ExportAsFixedFormat($Pdf,17)
    [pscustomobject]@{Pages=$taskDocument.ComputeStatistics(2);Odt=$Odt;Pdf=$Pdf}
    $taskDocument.Close(0)
} finally {$taskWord.Quit()}
