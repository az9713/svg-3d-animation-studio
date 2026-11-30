$ErrorActionPreference = 'Stop'
$filmRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$blenderExe = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
Set-Location -LiteralPath $filmRoot
function Invoke-Gate([string]$native, [string]$script, [string]$log, [string[]]$extra = @()) {
    & $blenderExe --factory-startup -b $native --python-exit-code 1 -t 2 --python $script @extra *> (Join-Path $PSScriptRoot $log)
    if ($LASTEXITCODE -ne 0) { throw "Gate failed: $script ($log)" }
}
Invoke-Gate 'scene.blend' 'qa/r6/physical.py' 'physical.log'
Invoke-Gate 'scene.blend' 'qa/r6/joint-frames.py' 'joint-frames.log'
Invoke-Gate 'scene.blend' 'qa/r6/support-obstacles.py' 'support-obstacles.log'
Invoke-Gate 'scene.blend' 'qa/r6/hosting.py' 'hosting.log'
Invoke-Gate 'scene.blend' 'qa/r6/book-ink-check.py' 'book-ink-check.log'
Invoke-Gate 'scene.blend' 'qa/r6/hosting.py' 'suspended-vein-control.log' @('--','--suspended-control')
Invoke-Gate 'snapshots/r4-before-r5-20261129/scene.blend' 'qa/r6/length-control.py' 'length-control.log'
Invoke-Gate 'qa/r5/iterations/candidate-02/scene.blend' 'qa/r6/joint-frames.py' 'known-bad-joint-control.log' @('--','--control')
Invoke-Gate 'qa/r5/iterations/candidate-02/scene.blend' 'qa/r6/hosting.py' 'known-bad-vein-control.log' @('--','--control')
Invoke-Gate 'qa/r5/iterations/candidate-04-ink-contact/scene.blend' 'qa/r6/support-obstacles.py' 'known-bad-support-control.log' @('--','--control')
Invoke-Gate 'scene.blend' 'qa/r6/original_scene_check.py' 'original-scene-check.log'
Invoke-Gate 'scene.blend' 'qa/r6/original_scene_check.py' 'mesh-sole-control.log' @('--','--control')
Invoke-Gate 'scene.blend' 'qa/r6/contour_consumption.py' 'contour-consumption.log'
Write-Output 'R6 physical instruments and rejecting controls complete. No artistic score.'
