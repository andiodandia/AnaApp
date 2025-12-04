param(
    [string]$source,
    [string]$target,
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$text
)

$textToTranslate = $text -join ' '
$translation = python -c "from deep_translator import GoogleTranslator; print(GoogleTranslator(source='$source', target='$target').translate('$textToTranslate'))"
Write-Host $translation
Set-Clipboard -Value $translation
