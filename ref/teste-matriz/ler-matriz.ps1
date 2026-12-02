# Le o sketch teste-matriz por N segundos e fala a tecla daquela posicao no keymap mvac (-Lado left|right). Guarda quais das 26 posicoes ja responderam e o que deu errado.
param([int]$Seconds = 600, [switch]$Speak, [ValidateSet('left', 'right')][string]$Lado = 'left')
$leg = if ($Lado -eq 'left') { @{
  'L1' = @{ 6 = 'crase'; 5 = '1'; 4 = '2'; 3 = '3'; 2 = '4'; 1 = '5' }
  'L2' = @{ 6 = 'Tab'; 5 = 'Q'; 4 = 'W'; 3 = 'E'; 2 = 'R'; 1 = 'T' }
  'L3' = @{ 6 = 'Esc'; 5 = 'A'; 4 = 'S'; 3 = 'D'; 2 = 'F'; 1 = 'G' }
  'L4' = @{ 6 = 'Shift'; 5 = 'Z'; 4 = 'X'; 3 = 'C'; 2 = 'V'; 1 = 'B' }
  'L5' = @{ 2 = 'Win'; 1 = 'espaco' }
} } else { @{
  'L1' = @{ 1 = '6'; 2 = '7'; 3 = '8'; 4 = '9'; 5 = '0'; 6 = 'Caps' }
  'L2' = @{ 1 = 'Y'; 2 = 'U'; 3 = 'I'; 4 = 'O'; 5 = 'P'; 6 = 'barra invertida' }
  'L3' = @{ 1 = 'H'; 2 = 'J'; 3 = 'K'; 4 = 'L'; 5 = 'ponto e virgula'; 6 = 'aspas' }
  'L4' = @{ 1 = 'N'; 2 = 'M'; 3 = 'virgula'; 4 = 'ponto'; 5 = 'barra'; 6 = 'Shift' }
  'L5' = @{ 1 = 'Backspace'; 2 = 'Enter' }
} }
$voice = $null
if ($Speak) {
  try {
    Add-Type -AssemblyName System.Speech
    $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $pt = $voice.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'pt-*' } | Select-Object -First 1
    if ($pt) { $voice.SelectVoice($pt.VoiceInfo.Name) }
    $voice.Rate = 2
  } catch {}
}
function Say([string]$t, [bool]$bad) {
  try { if ($bad) { [Console]::Beep(350, 250) } else { [Console]::Beep(1200, 60) } } catch {}
  if ($voice) { $voice.SpeakAsyncCancelAll(); [void]$voice.SpeakAsync($t) }
}
$ok = New-Object 'System.Collections.Generic.HashSet[string]'
$bad = New-Object 'System.Collections.Generic.Dictionary[string,string]'
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $name = [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM1' } | Select-Object -First 1
  if (-not $name) { Start-Sleep -Milliseconds 300; continue }
  $sp = New-Object System.IO.Ports.SerialPort $name, 115200
  $sp.DtrEnable = $true; $sp.RtsEnable = $true; $sp.ReadTimeout = 300; $sp.NewLine = "`n"
  try { $sp.Open() } catch { Start-Sleep -Milliseconds 400; continue }
  [Console]::Out.WriteLine("# conectado em $name as $((Get-Date).ToString('HH:mm:ss'))")
  Start-Sleep -Milliseconds 300; try { $sp.Write('i') } catch {}
  while ((Get-Date) -lt $end) {
    try {
      $l = $sp.ReadLine().TrimEnd("`r")
      if ($l.StartsWith('VIVO')) { continue }
      [Console]::Out.WriteLine("$((Get-Date).ToString('HH:mm:ss')) $l")
      if ($l -match '^GND ([LC])(\d) on') {
        $w = if ($Matches[1] -eq 'L') { 'linha' } else { 'coluna' }
        $bad["GND $($Matches[1])$($Matches[2])"] = 'fio encostado no GND'; Say "$w $($Matches[2]) encostada no terra" $true
      }
      if ($l -match '^TECLA (L\d) C(\d) (\w+) on') {
        $r = $Matches[1]; $c = [int]$Matches[2]; $st = $Matches[3]; $pos = "$r C$c"
        $name2 = $null; if ($leg[$r].ContainsKey($c)) { $name2 = $leg[$r][$c] }
        if (-not $name2) { $bad[$pos] = 'posicao que nao existe'; Say "posicao errada, linha $($r.Substring(1)) coluna $c" $true }
        elseif ($st -eq 'OK') { [void]$ok.Add($pos); [void]$bad.Remove($pos); Say $name2 $false }
        elseif ($st -eq 'INVERTIDO') { $bad[$pos] = "diodo invertido ($name2)"; Say "$name2, diodo invertido" $true }
        else { $bad[$pos] = "sem diodo ou curto ($name2)"; Say "$name2, sem diodo" $true }
        [Console]::Out.WriteLine("# ok $($ok.Count)/26; problemas: $(($bad.GetEnumerator() | ForEach-Object { $_.Key + ' ' + $_.Value }) -join '; ')")
      }
    } catch [System.TimeoutException] {
    } catch { [Console]::Out.WriteLine("# porta caiu as $((Get-Date).ToString('HH:mm:ss'))"); break }
  }
  try { $sp.Close() } catch {}
  Start-Sleep -Milliseconds 500
}
$all = foreach ($r in 'L1', 'L2', 'L3', 'L4') { 6..1 | ForEach-Object { "$r C$_" } }; $all += 'L5 C2', 'L5 C1'
[Console]::Out.WriteLine("# FIM ok $($ok.Count)/26")
[Console]::Out.WriteLine("# faltaram: $(($all | Where-Object { -not $ok.Contains($_) } | ForEach-Object { $_ + ' (' + $leg[$_.Substring(0,2)][[int]$_.Substring(4)] + ')' }) -join ', ')")
[Console]::Out.WriteLine("# problemas: $(($bad.GetEnumerator() | ForEach-Object { $_.Key + ' ' + $_.Value }) -join '; ')")
