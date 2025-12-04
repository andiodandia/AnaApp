param(
    [string]$source,
    [string]$target,
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$text
)

# Set console to UTF-8 to handle Unicode characters
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

$textToTranslate = $text -join ' '
$translation = python -c "from deep_translator import GoogleTranslator; print(GoogleTranslator(source='$source', target='$target').translate('$textToTranslate'))"
Write-Host $translation
Set-Clipboard -Value $translation
