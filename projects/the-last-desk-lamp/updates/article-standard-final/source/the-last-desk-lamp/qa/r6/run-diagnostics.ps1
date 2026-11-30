param([switch]$Cycles)
$ErrorActionPreference = 'Stop'
$filmRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Set-Location -LiteralPath $filmRoot
$blenderExe = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$extraArgs = if ($Cycles) { @('--','--moth-diagnostic-cpu') } else { @() }
& $blenderExe --factory-startup -b scene.blend --python-exit-code 1 -t 2 --python qa/r6/diagnose.py @extraArgs *> (Join-Path $PSScriptRoot 'diagnostic-render.log')
if ($LASTEXITCODE -ne 0) { throw 'Matched diagnostic render failed' }
& $blenderExe --factory-startup -b scene.blend --python-exit-code 1 -t 2 --python qa/r6/macro_views.py @extraArgs *> (Join-Path $PSScriptRoot 'macro-render.log')
if ($LASTEXITCODE -ne 0) { throw 'Native small-part locating render failed' }
