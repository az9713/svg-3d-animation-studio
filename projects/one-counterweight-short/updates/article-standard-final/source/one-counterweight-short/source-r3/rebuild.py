"""Run the original source pipeline in an isolated package or the original tree.

Usage (ordinary Python): python source-r3/rebuild.py [--blender PATH]
No network, credentials, generation or paid requests are used.
"""
from pathlib import Path
import argparse,json,subprocess,sys,hashlib
from xml.etree import ElementTree as ET
from svgpathtools import parse_path,Line,CubicBezier

D=Path(__file__).resolve().parents[1]
ROOT=D.parent
p=argparse.ArgumentParser();p.add_argument('--blender',default=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe');a=p.parse_args()
parts=[]
for node in ET.parse(D/'design.svg').getroot().iter('{http://www.w3.org/2000/svg}path'):
    segs=[]
    for seg in parse_path(node.attrib['d']):
        if isinstance(seg,CubicBezier):c1,c2=seg.control1,seg.control2
        elif isinstance(seg,Line):c1,c2=seg.start,seg.end
        else:raise ValueError('Unsupported SVG segment '+str(type(seg)))
        segs.append([[v.real,v.imag] for v in [seg.start,c1,c2,seg.end]])
    parts.append(dict(name=node.attrib['id'],color=node.attrib['fill'],segments=segs))
(D/'curves.json').write_text(json.dumps(parts))
subprocess.run([a.blender,'--factory-startup','-b','--python-exit-code','1','-t','2','--python',str(ROOT/'tools'/'build.py'),'--',D.name],check=True)
print(json.dumps({'scene_sha256':hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest(),'svg_sha256':hashlib.sha256((D/'design.svg').read_bytes()).hexdigest(),'geometry_sha256':hashlib.sha256((D/'source-r3'/'final_geometry.py').read_bytes()).hexdigest()}))
