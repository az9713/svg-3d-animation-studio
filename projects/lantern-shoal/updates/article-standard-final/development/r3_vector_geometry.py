"""Flatten authored SVG paths to native shallow relief meshes, retaining source ids.
This is vector tessellation, not pixel tracing. PNG still supplies pigment gradients.
"""
import json,re,math,xml.etree.ElementTree as ET
import numpy as np
from svgpathtools import parse_path,Line
CHANGED=['dad-body','dad-head','dad-upper','dad-forearm','dad-elbow','dad-arm','dad-leg','boy-body','boy-head','boy-upper','boy-forearm','boy-elbow','boy-arm','boy-leg','dad-sleeve','boy-sleeve','dad-hand','dad-embrace-hand','boy-hand','boy-thumb','boat-deck','boat-landing','boat','pier','harbor','drawing']
def export_geometry(root):
 output={}
 for name in CHANGED:
  svg=ET.parse(root/'svg'/(name+'.svg')).getroot();shapes=[]
  def walk(el,matrix,style):
   tag=el.tag.split('}')[-1]
   if tag=='defs':return
   sty=dict(style);sty.update(el.attrib)
   mat=matrix.copy()
   for kind,args in re.findall(r'(translate|scale)\(([^)]*)\)',el.attrib.get('transform','')):
    vals=[float(v) for v in re.split(r'[ ,]+',args.strip())];t=np.eye(3)
    if kind=='translate':t[0,2]=vals[0];t[1,2]=vals[1] if len(vals)>1 else 0
    else:t[0,0]=vals[0];t[1,1]=vals[-1]
    mat=mat@t
   paths=[]
   if tag=='path':
    for sub in parse_path(el.attrib['d']).continuous_subpaths():
     points=[]
     for seg in sub:
      steps=max(1,math.ceil(seg.length()/8)) if isinstance(seg,Line) else 18
      points.extend([[seg.point(t/steps).real,seg.point(t/steps).imag] for t in range(steps)])
     if len(sub):points.append([sub[-1].end.real,sub[-1].end.imag])
     paths.append((points,sub.isclosed()))
   elif tag in ['ellipse','circle']:
    cx=float(el.get('cx',0));cy=float(el.get('cy',0));rx=float(el.get('rx',el.get('r',0)));ry=float(el.get('ry',el.get('r',0)))
    paths=[([[cx+rx*math.cos(i/32*math.tau),cy+ry*math.sin(i/32*math.tau)] for i in range(33)],True)]
   elif tag=='rect':
    x=float(el.get('x',0));y=float(el.get('y',0));w=float(el.get('width'));h=float(el.get('height'));paths=[([[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]],True)]
   for points,closed in paths:
    pts=[(mat@np.array([*p,1]))[:2].tolist() for p in points]
    if len(pts)<3:continue
    fill=sty.get('fill','#000000');stroke=sty.get('stroke','none');sw=float(sty.get('stroke-width','1'))*math.sqrt(abs(np.linalg.det(mat[:2,:2])))
    if fill!='none':shapes.append({'points':pts[:-1] if closed else pts,'kind':'surface','fill':fill,'opacity':float(sty.get('opacity',1)),'svg_id':el.get('id','')})
    if stroke!='none' and sw>0:
     # Continuous contour ribbon from offset normals, with real end caps.
     arr=np.array(pts);norm=[]
     for i in range(len(arr)):
      a=arr[max(0,i-1)];b=arr[min(len(arr)-1,i+1)];d=b-a;length=np.linalg.norm(d);norm.append(np.array([-d[1],d[0]])/(length or 1)*sw/2)
     ribbon=[(p+n).tolist() for p,n in zip(arr,norm)]+[(p-n).tolist() for p,n in reversed(list(zip(arr,norm)))]
     shapes.append({'points':ribbon,'kind':'ink-contour','fill':stroke,'opacity':float(sty.get('opacity',1)),'svg_id':el.get('id','')})
   for child in el:walk(child,mat,sty)
  walk(svg,np.eye(3),{})
  output[name]={'width':float(svg.get('width')),'height':float(svg.get('height')),'shapes':shapes}
 (root/'vector-geometry.json').write_text(json.dumps(output,separators=(',',':')))
