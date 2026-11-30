"""Cheap SVG-local routing inspection; no Blender or native writes."""
import json
from pathlib import Path
parts=json.loads((Path(__file__).resolve().parents[2]/'curves.json').read_text())
def cubic(a,b,c,d,t):return [(1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in range(2)]
polys=[]
for index in [0,7]:
    polys.append([cubic(*seg,j/36) for seg in parts[index]['segments'] for j in range(36)])
def inside(p,poly):
    x,y=p;hit=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:hit=not hit
    return hit
ROUTES=[[(.025,-.018),(.24,-.02),(.48,-.32),(.70,-.43)],[(.025,-.018),(.28,-.02),(.70,-.28),(1.02,-.32)],[(.025,-.018),(.28,-.02),(.65,.0),(.86,.0)],[(.055,.035),(.22,.08),(.40,.20),(.59,.28)],[(.055,.035),(.24,.11),(.49,.30),(.63,.45)],[(.055,.035),(.23,.14),(.34,.38),(.37,.60)]]
if __name__=='__main__':
    for k,controls in enumerate(ROUTES):
        valid=[]
        for j in range(128):
            x,y=cubic(*controls,j/127);src=(4+x/.0081,47-y/.0081)
            valid.append(all(any(inside((src[0]+dx,src[1]+dy),p) for p in polys) for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]))
        indices=[j for j,good in enumerate(valid) if good]
        print(k,len(indices),'supported interval',min(indices),max(indices),'interior unsupported',[j for j in range(min(indices),max(indices)+1) if not valid[j]])
