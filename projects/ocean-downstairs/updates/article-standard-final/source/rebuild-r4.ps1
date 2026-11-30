$ErrorActionPreference='Continue'
$blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$native=Join-Path $PSScriptRoot 'An Ocean Downstairs.blend'
foreach($step in @('build.py','refine.py','polish.py','ray_pose.py','final_pose.py','bank_fix.py')) {
 $args=@('--factory-startup','-t','2','--python-exit-code','1')
 if($step -ne 'build.py'){$args+=@('-b',$native)}else{$args+='-b'}
 $args+=@('--python',(Join-Path $PSScriptRoot $step))
 & $blender @args *> (Join-Path $PSScriptRoot "checks/$step-r4.log")
 if($LASTEXITCODE -ne 0){throw "$step failed: $LASTEXITCODE"}
 Write-Output "DONE $step"
}

