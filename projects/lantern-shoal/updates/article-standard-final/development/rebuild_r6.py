"""Offline original-pipeline rebuild from the exact saved editable SVG masters.

Without --from-svg, make_assets.py regenerates the authored R3/R4/R5/R6 masters.
Use --from-svg after manual edits so they are actually consumed by the native.
"""
from pathlib import Path
import argparse,subprocess,sys,os,json,hashlib
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--from-svg',action='store_true');p.add_argument('--blender',default=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe');a=p.parse_args()
if a.from_svg:
 import resvg_py
 from r3_vector_geometry import export_geometry
 for svg in (R/'svg').glob('*.svg'):(R/'textures'/(svg.stem+'.png')).write_bytes(resvg_py.svg_to_bytes(svg_string=svg.read_text()))
 export_geometry(R)
else:subprocess.run([sys.executable,str(R/'make_assets.py')],check=True,cwd=R)
env=os.environ.copy();env['LANTERN_PASS']='none'
subprocess.run([a.blender,'--factory-startup','-b','--python-exit-code','1','-t','2','--python',str(R/'build_scene.py')],check=True,cwd=R,env=env)
print(json.dumps(dict(native_sha256=hashlib.sha256((R/'lantern-shoal.blend').read_bytes()).hexdigest(),build_source_sha256=hashlib.sha256((R/'build_scene.py').read_bytes()).hexdigest(),embrace_svg_sha256=hashlib.sha256((R/'svg/dad-embrace-hand.svg').read_bytes()).hexdigest())))
