"""Bind actual paired native membranes/printed handles to the edited SVG contours."""
import bpy,json,hashlib,math
import numpy as np
from pathlib import Path
from mathutils import Vector

Q=Path(__file__).resolve().parent;D=Path(bpy.data.filepath).parent
parts=json.loads((D/'curves.json').read_text())
old=json.loads((D/'qa/r5/source-snapshot/the-last-desk-lamp/curves.json').read_text())
def samples(part):
    result=[]
    for seg in part['segments']:
        a,b,c,d=[np.array(v) for v in seg]
        for j in range(18):
            t=j/18;result.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    return np.array(result)
rows=[]
for index in [0,7]:
    source=samples(parts[index]);previous=samples(old[index])
    change=float(np.sqrt(((source[:,None,:]-previous[None,:,:])**2).sum(2)).min(1).max()*.0081)
    for side,hingename in [(-1,'Left wing hinge'),(1,'Right wing hinge')]:
        hinge=bpy.data.objects[hingename]
        mem=next(o for o in hinge.children if o.name.startswith('Continuous cambered SVG'))
        actual=np.array([[v.co.x,v.co.y] for v in mem.data.vertices])
        expected=np.column_stack((side*(source[:,0]-4)*.0081,(47-source[:,1])*.0081))
        err=float(np.sqrt(((expected[:,None,:]-actual[None,:,:])**2).sum(2)).min(1).max())
        assert err<.00003,(index,side,err)
        rows.append({'part':parts[index]['name'],'side':side,'svg_cubic_segments':len(parts[index]['segments']),'r5_cubic_segments':len(old[index]['segments']),'max_contour_change_from_r5_m':change,'max_authored_boundary_sample_to_actual_native_vertex_m':err,'membrane':mem.name})
    printed=[o for o in bpy.data.objects if o.name.startswith('SVG / '+parts[index]['name']) and o.type=='CURVE']
    assert len(printed)==2
    for o in printed:
        bez=o.data.splines[0].bezier_points
        assert len(bez)==len(parts[index]['segments'])
        errors=[]
        for side in [-1,1]:
            error=0
            for i,p in enumerate(bez):
                for actual,sourcepoint in [(p.co,parts[index]['segments'][i][0]),(p.handle_right,parts[index]['segments'][i][1]),(p.handle_left,parts[index]['segments'][i-1][2])]:
                    expected=Vector((side*(sourcepoint[0]-4)*.0055,(47-sourcepoint[1])*.0055,0))
                    error=max(error,(actual-expected).length)
            errors.append(error)
        assert min(errors)<.000001,(o.name,errors)
        rows.append({'printed_curve':o.name,'part':parts[index]['name'],'max_actual_cubic_handle_error_m':min(errors)})
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'svg_sha256':hashlib.sha256((D/'design.svg').read_bytes()).hexdigest(),'curves_sha256':hashlib.sha256((D/'curves.json').read_bytes()).hexdigest(),'rows':rows,'scope':'Actual native shape/handle consumption, not an artistic quality metric; SVG parser provenance is original r6_design.py XML parseback.'}
(Q/'contour-consumption.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
