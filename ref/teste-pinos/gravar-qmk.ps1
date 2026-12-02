# Grava um .hex no Pro Micro que esta rodando um sketch com serial (reinicia pelo toque de 1200 bps) ou que
# acabou de entrar no bootloader. Depois confere se o teclado apareceu no USB.
param([string]$Hex)
$av = "$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\avrdude\8.0.0-arduino1"
function Ports { [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $_ -ne 'COM1' } | Select-Object -Unique }
$old = @(Ports)
Write-Output "PORTAS_ANTES $($old -join ' ')"
if ($old.Count -gt 0) {
  try { $sp = New-Object System.IO.Ports.SerialPort $old[0], 1200; $sp.Open(); Start-Sleep -Milliseconds 200; $sp.Close() } catch { Write-Output "toque 1200: $($_.Exception.Message)" }
}
$boot = $null; $end = (Get-Date).AddSeconds(12)
while ((Get-Date) -lt $end -and -not $boot) {
  $boot = Ports | Where-Object { $old -notcontains $_ } | Select-Object -First 1
  if (-not $boot) { Start-Sleep -Milliseconds 100 }
}
if (-not $boot) { Write-Output 'SEM_BOOTLOADER: a porta do bootloader nao apareceu'; exit 2 }
Write-Output "BOOTLOADER $boot"
Start-Sleep -Milliseconds 400
$out = & "$av\bin\avrdude.exe" -C "$av\etc\avrdude.conf" -p atmega32u4 -c avr109 -P $boot -b 57600 -D "-Uflash:w:$($Hex):i" 2>&1
$code = $LASTEXITCODE
$out | Select-Object -Last 6 | ForEach-Object { Write-Output "$_" }
Write-Output "AVRDUDE exit $code"
if ($code -ne 0) { exit 1 }
Start-Sleep -Seconds 5
Get-CimInstance Win32_PnPEntity | Where-Object { $_.DeviceID -match 'VID_FEED&PID_4D54' } | Select-Object -First 4 Name, Status, DeviceID | Format-Table -AutoSize | Out-String -Width 180
Write-Output "PORTAS_DEPOIS $((Ports) -join ' ')"
