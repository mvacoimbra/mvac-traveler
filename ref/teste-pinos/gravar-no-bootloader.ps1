# Espera a porta do bootloader (qualquer COM fora a COM1) e grava na hora com o avrdude, sem reset por 1200 bps.
param([string]$Hex, [int]$WaitSeconds = 600, [int]$ReadSeconds = 10)
$av = "$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\avrdude\8.0.0-arduino1"
$end = (Get-Date).AddSeconds($WaitSeconds); $port = $null
while ((Get-Date) -lt $end -and -not $port) {
  $port = [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM1' } | Select-Object -First 1
  if (-not $port) { Start-Sleep -Milliseconds 150 }
}
if (-not $port) { Write-Output 'TIMEOUT: nenhuma porta apareceu'; exit 2 }
Write-Output "PORTA $port"
Start-Sleep -Milliseconds 400
$out = & "$av\bin\avrdude.exe" -C "$av\etc\avrdude.conf" -p atmega32u4 -c avr109 -P $port -b 57600 -D "-Uflash:w:$($Hex):i" 2>&1
$code = $LASTEXITCODE
$out | Select-Object -Last 8 | ForEach-Object { Write-Output "$_" }
Write-Output "AVRDUDE exit $code"
if ($code -ne 0) { exit 1 }
Start-Sleep -Seconds 3
$p2 = $null; $end = (Get-Date).AddSeconds(15)
while ((Get-Date) -lt $end -and -not $p2) {
  $p2 = [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM1' } | Select-Object -First 1
  if (-not $p2) { Start-Sleep -Milliseconds 300 }
}
Write-Output "PORTA_DEPOIS $p2"
if ($p2) { & "$PSScriptRoot\ler-serial.ps1" -Port $p2 -Seconds $ReadSeconds -Send t }
