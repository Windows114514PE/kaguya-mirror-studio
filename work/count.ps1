$ErrorActionPreference = "Stop"
$voice = New-Object -ComObject SAPI.SpVoice
$chinese=$voice.GetVoices("Language=804")
Write-Output $chinese.Count
$voice.Voice=$chinese.Item(0)
Write-Output $voice.Voice.GetDescription()
$voice.Rate=1
$folder = Join-Path $PSScriptRoot 'sapi'
[System.IO.Directory]::CreateDirectory($folder) | Out-Null
$parts='一','二','三','四','五','六','七','八','预备','走','停','再来','换边','定','右勾','左勾','打开','交叉','抬头','落','收','伸','右','左','下','抬','转','蹲','跳','提膝','推','开','捧脸','右踢','左踢','起','压','并','回','点'
for ($i=0; $i -lt $parts.Length; $i++) {
 $ss = New-Object -ComObject SAPI.SpFileStream
 $ss.Open((Join-Path $folder (''+($i+1)+'.wav')),3,$false)
 $voice.AudioOutputStream=$ss
 $null=$voice.Speak($parts[$i],0)
 $null=$voice.WaitUntilDone(5000)
 $ss.Close()
}
Get-ChildItem -LiteralPath $folder | Select-Object Name,Length | Format-Table
