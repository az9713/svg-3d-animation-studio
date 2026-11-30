$ErrorActionPreference='Continue'
$blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
foreach($step in @('physical.py','motion_manifest.py','contact_audit.py')){
 & $blender --factory-startup -b 'An Ocean Downstairs.blend' -t 2 --python-exit-code 1 --python $step *> "checks/$step-check-r4.log"
 Write-Output "CHECK $step EXIT $LASTEXITCODE"
}
