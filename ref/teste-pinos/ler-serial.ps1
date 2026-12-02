# Le a serial do teste de pinos por N segundos. Se a placa reiniciar e a porta cair, reconecta sozinho.
# -Speak: o PC fala o nome do pino a cada toque detectado (e da um bipe), para dar retorno na hora.
param([string]$Port = '', [int]$Seconds = 12, [string]$Send = '', [switch]$Quiet, [switch]$Speak, [switch]$Links)
$voice = $null
if ($Speak) {
  try {
    Add-Type -AssemblyName System.Speech
    $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $pt = $voice.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'pt-*' } | Select-Object -First 1
    if ($pt) { $voice.SelectVoice($pt.VoiceInfo.Name) }
    $voice.Rate = 2
    [Console]::Out.WriteLine("# voz: $($voice.Voice.Name)")
  } catch { [Console]::Out.WriteLine("# sem voz: $($_.Exception.Message)") }
}
function Say([string]$pin) {
  try { [Console]::Beep(1200, 80) } catch {}
  if ($voice) {
    $t = switch -Regex ($pin) { '^TXO$' { 'T X' } '^RXI$' { 'R X' } '^A(\d)$' { "A $($Matches[1])" } default { $pin } }
    $voice.SpeakAsyncCancelAll(); [void]$voice.SpeakAsync("pino $t")
  }
}
$seen = New-Object System.Collections.Generic.List[string]
$linkSeen = New-Object 'System.Collections.Generic.HashSet[string]'
function Nome([string]$pin) { switch -Regex ($pin) { '^TXO$' { 'T X' } '^RXI$' { 'R X' } '^A(\d)$' { "A $($Matches[1])" } default { $pin } } }
function Say2([string]$t) { try { [Console]::Beep(1200, 60) } catch {}; if ($voice) { [void]$voice.SpeakAsync($t) } }
$end = (Get-Date).AddSeconds($Seconds); $sent = $false
while ((Get-Date) -lt $end) {
  $name = $Port
  if ($name -eq '') { $name = [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM1' } | Select-Object -First 1 }
  if (-not $name) { Start-Sleep -Milliseconds 300; continue }
  $sp = New-Object System.IO.Ports.SerialPort $name, 115200
  $sp.DtrEnable = $true; $sp.RtsEnable = $true; $sp.ReadTimeout = 300; $sp.NewLine = "`n"
  try { $sp.Open() } catch { Start-Sleep -Milliseconds 400; continue }
  [Console]::Out.WriteLine("# conectado em $name as $((Get-Date).ToString('HH:mm:ss'))")
  if ($Send -ne '' -and -not $sent) { Start-Sleep -Milliseconds 300; try { $sp.Write($Send); $sent = $true } catch {} }
  while ((Get-Date) -lt $end) {
    try {
      $l = $sp.ReadLine().TrimEnd("`r")
      if ($Links -and $l -match '^LINK (\S+)->(\S+) on') {
        $k = (@($Matches[1], $Matches[2]) | Sort-Object) -join ' e '
        if (-not $linkSeen.Contains($k)) { [void]$linkSeen.Add($k); Say2 "$(Nome $Matches[1]) com $(Nome $Matches[2])" }
      }
      if ($l -match '^LINK (\S+)->(\S+) off') { $k = (@($Matches[1], $Matches[2]) | Sort-Object) -join ' e '; [void]$linkSeen.Remove($k) }
      if ($l -match '^GND pino=(\S+) on') {
        $p = $Matches[1]; Say $p
        if (-not $seen.Contains($p)) { $seen.Add($p); [Console]::Out.WriteLine("# detectados ate agora: $($seen -join ' ')") }
      }
      if (-not ($Quiet -and ($l.StartsWith('VIVO') -or ($l.StartsWith('LINK') -and -not $Links)))) { [Console]::Out.WriteLine("$((Get-Date).ToString('HH:mm:ss')) $l") }
    } catch [System.TimeoutException] {
    } catch { [Console]::Out.WriteLine("# porta caiu as $((Get-Date).ToString('HH:mm:ss')) (reset ou curto na alimentacao)"); try { [Console]::Beep(400, 300) } catch {}; break }
  }
  try { $sp.Close() } catch {}
  Start-Sleep -Milliseconds 500
}
[Console]::Out.WriteLine("# FIM detectados: $($seen -join ' ')")
