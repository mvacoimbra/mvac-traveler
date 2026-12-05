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
# O bootloader e detectado pelo dispositivo USB presente (classe Ports), e nao pela lista de nomes de porta: o
# Windows as vezes guarda o nome de uma porta que ja sumiu (ex. COM10), e o bootloader volta com o mesmo nome.
function Portas-Usb {
  Get-PnpDevice -PresentOnly -Class Ports -ErrorAction SilentlyContinue | Where-Object { $_.InstanceId -like 'USB*' -and $_.FriendlyName -match '\((COM\d+)\)' } |
    ForEach-Object { [pscustomobject]@{ Porta = ([regex]::Match($_.FriendlyName, 'COM\d+')).Value; Id = $_.InstanceId } }
}
$base = @(Portas-Usb | ForEach-Object { $_.Id })
Write-Output "# [$Lado] esperando bootloader; portas USB antes: $((Portas-Usb | ForEach-Object { $_.Porta }) -join ' ') as $((Get-Date).ToString('HH:mm:ss'))"
$end = (Get-Date).AddMinutes($Minutos); $feitas = 0
while ((Get-Date) -lt $end -and $feitas -lt $Placas) {
  $novo = Portas-Usb | Where-Object { $base -notcontains $_.Id } | Select-Object -First 1
  if (-not $novo) { Start-Sleep -Milliseconds 100; continue }
  $boot = $novo.Porta
  Write-Output "# [$Lado] bootloader em $boot ($($novo.Id)) as $((Get-Date).ToString('HH:mm:ss.fff'))"
  try { [Console]::Beep(1500, 120) } catch {}
  $ok = $false
  for ($k = 0; $k -lt 60 -and -not $ok; $k++) {
    Start-Sleep -Milliseconds 100
    if (-not (Portas-Usb | Where-Object { $_.Porta -eq $boot })) { Write-Output '# porta sumiu'; break }
    $a = @('-C', "$av\etc\avrdude.conf", '-p', 'atmega32u4', '-c', 'avr109', '-P', $boot, '-b', '57600', '-D', "-Uflash:w:$($Hex):i")
    if ($Lado -ne 'manter') { $a += "-Ueeprom:w:$($eep):a" }
    $out = & "$av\bin\avrdude.exe" @a 2>&1
    if ($LASTEXITCODE -eq 0) { $ok = $true; $out | Select-String 'verified' | ForEach-Object { Write-Output "$_" } }
    elseif ($k % 10 -eq 0) { Write-Output "# tentativa $k falhou: $(($out | Select-String 'rror' | Select-Object -First 1))" }
  }
  if ($ok) { $feitas++; Write-Output "GRAVOU [$Lado] placa $feitas de $Placas as $((Get-Date).ToString('HH:mm:ss'))"; try { [Console]::Beep(800, 150); [Console]::Beep(1200, 250) } catch {} }
  Start-Sleep -Seconds 2; $base = @(Portas-Usb | ForEach-Object { $_.Id })
}
Write-Output "FIM [$Lado] gravadas $feitas de $Placas"
