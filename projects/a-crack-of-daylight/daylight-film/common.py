import bpy,math,random,json,sys,os
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector,Matrix
from pathlib import Path
D=Path(__file__).resolve().parent
def obj(name,data=None,parent=None):
 o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.parent=parent;return o
def mesh(name,vs,fs,m=None,parent=None,smooth=True):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();o=obj(name,d,parent)
 if m:d.materials.append(m)
 if smooth:
  for p in d.polygons:p.use_smooth=True
 return o
def material(name,c,metal=0,rough=.42):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough;return m
def bs(m):return m.node_tree.nodes.get('Principled BSDF')
def node(m,k):return m.node_tree.nodes.new(k)
def link(m,a,out,b,inp):m.node_tree.links.new(a.outputs[out],b.inputs[inp])
def noise(m,scale,detail=3):
 q=node(m,'ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;return q
def bump(m,scale,dist,strength=.22):
 q=noise(m,scale);b=node(m,'ShaderNodeBump');b.inputs['Distance'].default_value=dist;b.inputs['Strength'].default_value=strength;link(m,q,'Fac',b,'Height');link(m,b,'Normal',bs(m),'Normal')
def ramp(m,src,output,colors):
 r=node(m,'ShaderNodeValToRGB');c=r.color_ramp
 for i,(x,col) in enumerate(colors):
  e=c.elements[i] if i<2 else c.elements.new(x);e.position=x;e.color=(*col,1)
 link(m,src,output,r,'Fac');return r
def uvball(name,loc,scale,m,parent=None,seg=28,rings=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings);o=bpy.context.object;o.name=name;o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube(name,pts,rads,m,parent=None,n=7):
 vs=[];fs=[]
 for i,pt in enumerate(pts):
  t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
  a=t.cross(Vector((0,0,1)) if abs(t.z)<.94 else Vector((0,1,0))).normalized();b=t.cross(a).normalized()
  for k in range(n):vs.append(tuple(Vector(pt)+rads[i]*(a*cos(2*pi*k/n)+b*sin(2*pi*k/n))))
 for j in range(len(pts)-1):
  for k in range(n):fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
 fs+=[tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))]
 return mesh(name,vs,fs,m,parent)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def keyed(o,attr,f):o.keyframe_insert(data_path=attr,frame=f)
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def path_surface(x,y):
 u=max(0,min(1.36,(x-.48)/3.27))
 return (.012+.39*u**1.65+(.12+.029*cos(u*26))*y*y)*sm((x-.34)/.25)
def bank(x,y):
 front=1-sm((abs(y)-.96)/.62)
 end=1-sm((x-5.8)/.8)
 return max(0,path_surface(x,y)-.009)*front*end
def curve(t,keys):
 for (a,v),(b,w) in zip(keys,keys[1:]):
  if t<=b:return v+(w-v)*sm((t-a)/(b-a))
 return keys[-1][1]
def tilt(f):return math.radians(2.1+8.4*sm((f-77)/86))
def floorheight(x,y):
 if .48<x<3.75 and abs(y)<.56:return .012+.39*((x-.48)/3.27)**1.65
 return .01
def texmat(name,file,emissive=False):
 m=material(name,(.5,.5,.5));t=node(m,'ShaderNodeTexImage');t.image=bpy.data.images.load(str(D/file),check_existing=True)
 if emissive:
  e=node(m,'ShaderNodeEmission');link(m,t,'Color',e,'Color');e.inputs['Strength'].default_value=.75;link(m,e,0,m.node_tree.nodes.get('Material Output'),'Surface')
 else:link(m,t,'Color',bs(m),'Base Color')
 return m
def uvset(o,uvs):
 u=o.data.uv_layers.new()
 for loop in o.data.loops:u.data[loop.index].uv=uvs[loop.vertex_index]
def area(name,loc,color,power,size,target):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=obj(name,d);o.location=loc;aim(o,target);return o

