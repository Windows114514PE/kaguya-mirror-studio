$ErrorActionPreference = 'Stop'
$voice = New-Object -ComObject SAPI.SpVoice
$voice.Voice = $voice.GetVoices('Language=804').Item(0)
$voice.Rate=0
$folder = Join-Path $PSScriptRoot 'notes'
[System.IO.Directory]::CreateDirectory($folder) | Out-Null
$items = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'narrate.txt') -Encoding UTF8
$n=0
foreach($item in $items) {
 if (($args -contains 'fix') -and ($n -notin 423,982,985)) { $n++; continue }
 $ss = New-Object -ComObject SAPI.SpFileStream
 $path = Join-Path $folder ($n.ToString('D4')+'.wav')
 $ss.Open($path,3,$false)
 $voice.AudioOutputStream=$ss
 $null=$voice.Speak($item,0)
 $null=$voice.WaitUntilDone(12000)
 $ss.Close()
 $n++
 if ($n % 200 -eq 0) {Write-Output $n}
}
Write-Output ('completed '+$n)
