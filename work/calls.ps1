$ErrorActionPreference = 'Stop'
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Voice = $voice.GetVoices('Language=804').Item(0)
$voice.Rate=2
$folder = Join-Path $PSScriptRoot 'voice-cues'
[System.IO.Directory]::CreateDirectory($folder) | Out-Null
$parts = (Get-Content -LiteralPath (Join-Path $PSScriptRoot 'calls.txt') -Encoding UTF8 | ForEach-Object { ($_ -split ' ') | Select-Object -Skip 1 }) | Sort-Object -Unique
foreach($item in $parts) {
 $ss = New-Object -ComObject SAPI.SpFileStream
 $ss.Open((Join-Path $folder ($item+'.wav')),3,$false)
 $voice.AudioOutputStream=$ss
 $null=$voice.Speak($item,0)
 $null=$voice.WaitUntilDone(5000)
 $ss.Close()
}
Write-Output $parts.Count
