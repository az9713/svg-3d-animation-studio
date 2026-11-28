"""Simplify colour boundaries and fit light fields to visible surfaces."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
import cv2
import numpy as np
from build_plates import ROOT

NUM=r'-?(?:\d*\.)?\d+'
NS='{http://www.w3.org/2000/svg}'
def polygons(d,offset,scale):
    for loop in re.findall(r'M([^Z]+)Z',d):
        pos=np.fromstring(re.sub(r'(?<=[\d.])-',' -',loop.split('C')[0]),sep=' ')
        if pos.size!=2: continue
        coords=np.array([float(n) for n in re.findall(NUM,loop[loop.index('C')+1:])]).reshape(-1,3,2)
        ends=np.vstack((pos,coords[:-1,2]))
        t=np.array([0,.25,.5,.75])[:,None,None]
        sampled=((1-t)**3*ends+3*(1-t)**2*t*coords[:,0]+3*(1-t)*t*t*coords[:,1]+t**3*coords[:,2]).transpose(1,0,2).reshape(-1,2)
        compact=cv2.approxPolyDP(np.float32((sampled+offset)*scale),.37,True).reshape(-1,2)
        if len(compact)>=3: yield np.rint(2*compact).astype(np.int32)

def commands(poly):
    x,y=poly[0]
    delta=np.diff(poly,axis=0)
    pairs=' '.join(f'{dx} {dy}' for dx,dy in delta)
    return f'M{x} {y}l'+pairs.replace(' -','-')+'z'

def hexcolor(p):
    return '#'+''.join(f'{int(i):02x}' for i in np.clip(np.rint(p),0,255))

def finish(p,work):
    slug=p['id'];src=ROOT/'vector'/(slug+'.svg');root=ET.parse(work/(slug+'.svg')).getroot()
    # Resolve all contours onto one common half-unit grid, keeping the paint order.
    objects=[]; allpaths=[]; owner=np.full((512,768),-1,np.int32)
    for obj in root.findall(NS+'g'):
        g=obj.find(NS+'g');scale=float(re.findall(NUM,g.get('transform'))[0]); paths=[]
        for path in g:
            ofs=np.array([float(v) for v in re.findall(NUM,path.get('transform'))])
            polys=list(polygons(path.get('d'),ofs,scale))
            if not polys: continue
            idx=len(allpaths)
            cv2.fillPoly(owner,polys,idx,shift=1)
            entry=[path.get('fill'),''.join(map(commands,polys)),polys]
            allpaths.append(entry);paths.append(entry)
        objects.append((obj.get('id'),paths))
    reference=slug+'-final' if slug=='antler-ferry' else slug
    rgb=cv2.cvtColor(cv2.resize(cv2.imread(str(ROOT/'references'/(reference+'.png'))),(768,512),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
    # Ignore border pixels when sampling. A neighbouring colour should never shade this part.
    mask=(cv2.erode(owner.astype(np.float32),np.ones((3,3),np.uint8))==owner)&(cv2.dilate(owner.astype(np.float32),np.ones((3,3),np.uint8))==owner)
    counts=np.bincount(owner[mask & (owner>=0)],minlength=len(allpaths))
    defs=[]
    for k in np.argsort(counts)[-150:]:
        if counts[k]<50: continue
        y,x=np.nonzero(mask & (owner==k)); colors=rgb[y,x].astype(float)
        xy=np.stack((x-x.mean(),y-y.mean()),axis=1)
        slope=np.linalg.lstsq(xy, colors-colors.mean(axis=0),rcond=None)[0]
        axis=np.linalg.svd(slope,full_matrices=False)[0][:,0]
        proj=xy@axis
        lo,hi=np.percentile(proj,[4,96])
        if hi-lo<7: continue
        stops=[np.median(colors[proj<=lo],axis=0),np.median(colors[(proj>=np.percentile(proj,35))&(proj<=np.percentile(proj,65))],axis=0),np.median(colors[proj>=hi],axis=0)]
        if np.linalg.norm(stops[0]-stops[2])<8:continue
        center=np.array([x.mean(),y.mean()])
        a,b=2*(center+axis*lo),2*(center+axis*hi)
        gid=f'light{k}'
        defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}">'+''.join(f'<stop offset="{i*.5:g}" stop-color="{hexcolor(c)}"/>' for i,c in enumerate(stops))+'</linearGradient>')
        allpaths[k][0]=f'url(#{gid})'
    layers=[]
    for name,paths in objects:
        # Combine consecutive patches only when they have identical paint.
        bits=[];previous=None
        for fill,d,_ in paths:
            if previous==fill:bits[-1]+=d
            else:
                if previous is not None:bits[-1]+='"/>'
                bits.append(f'<path fill="{fill}" d="{d}');previous=fill
        if bits:bits[-1]+='"/>'
        layers.append(f'<g id="{name}">'+''.join(bits)+'</g>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 1536 1024" role="img" aria-labelledby="title"><title id="title">{p["title"]}</title><defs>'+''.join(defs)+'</defs>'+''.join(layers)+'</svg>'
    src.write_text(svg,encoding='utf-8')
    print(slug,len(svg),len(defs),flush=True)

if __name__=='__main__':
    import os,shutil,tempfile
    work=Path(tempfile.gettempdir())/'story-plates-unoptimized';work.mkdir(exist_ok=True)
    for project in json.loads((ROOT/'briefs.json').read_text('utf-8')):
        raw=ROOT/'vector'/(project['id']+'.svg')
        if 'translate(' in raw.read_text('utf-8')[:500]:shutil.copyfile(raw,work/raw.name)
        finish(project,work)
