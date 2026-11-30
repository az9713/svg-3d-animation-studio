import bpy,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from body_contact_instrument import geometry,pair,EPS
O=bpy.data.objects;S=bpy.context.scene;D=Path(bpy.data.filepath).parent;Q=D/'support-contact';Q.mkdir(exist_ok=True);frames=[1,60,65,70,80,88,100,130,149,166.5,169,177,200,290,384];rows=[];contacts=[]
def projected_contact(body,canvas):
 best=None
 def cross(a,b):return a.x*b.y-a.y*b.x
 for ct in canvas['tri']:
  T=[canvas['vs'][i] for i in ct];n=(T[1]-T[0]).cross(T[2]-T[0])
  if n.length<1e-12:continue
  n.normalize()
  if n.z<.9:continue
  orientation=1 if cross(T[1]-T[0],T[2]-T[0])>0 else -1;offset=n.dot(T[0])
  for bt in body['tri']:
   poly=[body['vs'][i] for i in bt]
   if max(p.x for p in poly)<min(p.x for p in T) or min(p.x for p in poly)>max(p.x for p in T) or max(p.y for p in poly)<min(p.y for p in T) or min(p.y for p in poly)>max(p.y for p in T):continue
   for k in range(3):
    a,b=T[k],T[(k+1)%3];edge=b-a;out=[]
    for j,P in enumerate(poly):
     R=poly[(j+1)%len(poly)];da=orientation*cross(edge,P-a);db=orientation*cross(edge,R-a)
     if da>=0:out.append(P)
     if (da<0)!=(db<0):out.append(P+(R-P)*(da/(da-db)))
    poly=out
    if not poly:break
   for p in poly:
    z=(offset-n.x*p.x-n.y*p.y)/n.z;gap=p.z-z
    if best is None or gap<best['vertical_gap']:best={'vertical_gap':gap,'pants_point':list(p),'canvas_point':[p.x,p.y,z],'pants_triangle':list(bt),'canvas_triangle':list(ct)}
 return best
if '--full' in sys.argv:frames=[1+k*.5 for k in range(767)]
elif (D/'support-poses.json').exists():
 authored=json.loads((D/'support-poses.json').read_text())
 if len(authored)<767:frames=[r['frame'] for r in authored]
if '--one' in sys.argv:frames=[float(sys.argv[sys.argv.index('--one')+1])];Q=D/('support-contact-one-'+str(frames[0]));Q.mkdir(exist_ok=True)
for f in frames:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();stage=O['WEATHERMAN master root'].parent;inv=stage.matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get();cache={}
 def geom(n):
  if n not in cache:cache[n]=geometry(O[n],inv,dg)
  return cache[n]
 floor=[o for o in O if o.name.startswith('BODY porch')];chair=[o for o in O if o.name.startswith(('Chair front leg','Chair back leg','Chair back','Striped chair sling'))]
 for n in ['Heavy black boot','Heavy black boot.001']+[o.name for o in chair if o.name.startswith(('Chair front leg','Chair back leg'))]:
  g=geom(n);low=min(v.z for v in g['vs']);vs=[v for v in g['vs'] if v.z<low+.000001];gaps=[]
  for v in vs:
   hits=[geom(o.name)['tree'].ray_cast(v+Vector((0,0,.001)),Vector((0,0,-1)),1)[0] for o in floor];hits=[h for h in hits if h is not None];gaps.append(v.z-max((h.z for h in hits),default=-1000))
  contacts.append({'frame':f,'part':n,'sole_or_miter_lowest_z':low,'support_gaps_at_lowest_vertices':gaps})
 for human in ['Ochre parka body','BODY trouser pelvis seat','Trouser thigh','Trouser thigh.001','Wool shin','Wool shin.001','Heavy black boot','Heavy black boot.001']:
  for ob in chair:
   r=pair(geom(human),geom(ob.name));
   if r['inside_vertices'] or r['narrow_crossing']:rows.append({'frame':f,'human':human,'obstacle':ob.name,**r})
 # Actual seat surface against actual canvas, not an ankle or hip proxy.
 if O['Pelvis pivot'].location.y>.199:
  seat=geom('BODY trouser pelvis seat');best=None
  for v in seat['vs']:
   for ob in chair:
    if not ob.name.startswith('Striped'):continue
    h=geom(ob.name)['tree'].ray_cast(v+Vector((0,0,.001)),Vector((0,0,-1)),.1)[0]
    if h is not None:
     gap=v.z-h.z
     if best is None or abs(gap)<abs(best['gap']):best={'gap':gap,'pants_vertex':list(v),'canvas_hit':list(h),'canvas':ob.name}
  contacts.append({'frame':f,'part':'BODY trouser pelvis seat','actual_canvas_support':best})
  exact=None
  for ob in chair:
   if not ob.name.startswith('Striped'):continue
   candidate=projected_contact(seat,geom(ob.name))
   if candidate is not None and (exact is None or candidate['vertical_gap']<exact['vertical_gap']):exact={**candidate,'canvas':ob.name}
  contacts[-1]['seated_fraction']=O['Pelvis pivot'].location.y/.24;contacts[-1]['full_seat_contact_required']=O['Pelvis pivot'].location.y/.24>=.9999;contacts[-1]['actual_triangle_canvas_support']=exact
 print('BODY_SUPPORT',f,flush=True)
(Q/'intersections.json').write_text(json.dumps(rows,indent=2));(Q/'actual-support.json').write_text(json.dumps(contacts,indent=2));(Q/'summary.json').write_text(json.dumps({'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'frames':frames,'intersecting_pairs':len(rows),'maximum_depth':max((r['maximum_depth'] for r in rows),default=0),'epsilon':EPS},indent=2));print('BODY_SUPPORT_DONE',len(rows),flush=True)
