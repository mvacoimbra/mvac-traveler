# Espera um Pro Micro entrar no bootloader (porta COM nova) e grava o firmware QMK.
# Tenta varias vezes enquanto a porta existir, porque o Windows as vezes demora a liberar a porta do caterina.
# uso: gravar-metade.ps1 -Lado right|left|manter [-Modelo v3_mx|scratch] [-Keymap mvac] [-Minutos 30] [-Placas 1]
#   right/left: grava tambem a lateralidade na EEPROM (EE_HANDS).
#   manter: grava so o firmware e mantem o lado que ja esta na EEPROM, entao a ordem das placas nao importa.
#           Placa nova nunca teve o lado gravado: na primeira vez usar left ou right.
param([ValidateSet('left', 'right', 'manter')][string]$Lado, [int]$Minutos = 30, [int]$Placas = 1,
      [ValidateSet('v3_mx', 'scratch')][string]$Modelo = 'v3_mx', [string]$Keymap = 'mvac')
$Hex = Join-Path $PSScriptRoot "hex\mvac_traveler_$($Modelo)_$($Keymap).hex"
if (-not (Test-Path $Hex)) { Write-Output "nao existe $Hex; rodar firmware/compilar.sh $Modelo $Keymap"; exit 1 }
Write-Output "# firmware: $Hex"
$av = "$env:LOCALAPPDATA\Arduino15\packages\arduino\tools\avrdude\8.0.0-arduino1"
$eep = Join-Path $PSScriptRoot "eeprom\eeprom-$($Lado)hand.eep"
$base = @([System.IO.Ports.SerialPort]::GetPortNames())
Write-Output "# [$Lado] esperando bootloader; portas antes: $($base -join ' ') as $((Get-Date).ToString('HH:mm:ss'))"
$end = (Get-Date).AddMinutes($Minutos); $feitas = 0
while ((Get-Date) -lt $end -and $feitas -lt $Placas) {
  $boot = [System.IO.Ports.SerialPort]::GetPortNames() | Where-Object { $base -notcontains $_ } | Select-Object -First 1
  if (-not $boot) { Start-Sleep -Milliseconds 100; continue }
  Write-Output "# [$Lado] bootloader em $boot as $((Get-Date).ToString('HH:mm:ss'))"
  $ok = $false
  for ($k = 0; $k -lt 15 -and -not $ok; $k++) {
    Start-Sleep -Milliseconds 300
    if (-not ([System.IO.Ports.SerialPort]::GetPortNames() -contains $boot)) { Write-Output '# porta sumiu'; break }
    $a = @('-C', "$av\etc\avrdude.conf", '-p', 'atmega32u4', '-c', 'avr109', '-P', $boot, '-b', '57600', '-D', "-Uflash:w:$($Hex):i")
    if ($Lado -ne 'manter') { $a += "-Ueeprom:w:$($eep):a" }
    $out = & "$av\bin\avrdude.exe" @a 2>&1
    if ($LASTEXITCODE -eq 0) { $ok = $true; $out | Select-String 'verified' | ForEach-Object { Write-Output "$_" } }
    else { Write-Output "# tentativa $k falhou: $(($out | Select-String 'rror' | Select-Object -First 1))" }
  }
  if ($ok) { $feitas++; Write-Output "GRAVOU [$Lado] placa $feitas de $Placas as $((Get-Date).ToString('HH:mm:ss'))" }
  Start-Sleep -Seconds 2; $base = @([System.IO.Ports.SerialPort]::GetPortNames())
}
Write-Output "FIM [$Lado] gravadas $feitas de $Placas"
