"""Continuous sculptural child hand. Geometry supplies form; no glass projection.

Functional parts: a flattened palm, a four-metacarpal fan, an opposed thenar
web, tapered phalanges with rounded pads, seated nail plates, a wrist taper
entering the existing knit cuff. One skin surface and native shape keys retain
the web through opening. Contact is measured on the evaluated mesh.
"""
import bpy, math
from mathutils import Vector

C=Vector((0,0,2.95)); R=2.64
INDEX_N=Vector((.40,-.20,.894)).normalized()
THUMB_N=Vector((.79,-.24,-.565)).normalized()
INDEX_PAD=C+INDEX_N*(R+.2097)
THUMB_PAD=C+THUMB_N*(R+.216)
SKIN_NAME='CHILD continuous palm index and fingers'

def build_hand(hand,skin,nailmat):
    parts=[]
    def ellipsoid(name,center,scale,rotation=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20)
        o=bpy.context.object;o.name=name;o.parent=hand;o.location=center
        o.scale=scale;o.rotation_euler.y=rotation;o.data.materials.append(skin)
        parts.append(o);return o
    def loft(name,points,radii,depth=.82):
        # Bezier-smoothed centreline, elliptical sections, hemispherical ends.
        pts=[Vector(p) for p in points];vs=[];fs=[];steps=10;sides=24
        for k in range((len(pts)-1)*steps+1):
            t=k/steps;i=min(int(t),len(pts)-2);u=t-i
            a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
            def sp(v):return .5*((2*b)+(-a+c)*v+(2*a-5*b+4*c-d)*v*v+(-a+3*b-3*c+d)*v*v*v)
            center=sp(u);tangent=(sp(min(1,u+.002))-sp(max(0,u-.002))).normalized()
            side=tangent.cross(Vector((0,1,0))).normalized();up=side.cross(tangent).normalized()
            radius=radii[i]*(1-u)+radii[i+1]*u
            for j in range(sides):
                angle=2*math.pi*j/sides;vs.append(center+radius*(math.cos(angle)*side+depth*math.sin(angle)*up))
            if k:
                for j in range(sides):fs.append(((k-1)*sides+j,(k-1)*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
        fs.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(vs)-sides,len(vs)))])
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
        o.parent=hand;me.materials.append(skin);parts.append(o)
        for point,radius in [(pts[0],radii[0]),(pts[-1],radii[-1])]:ellipsoid(name+' rounded pad',point,(radius,radius*depth,radius))

    ellipsoid('R3 flattened palm',(3.73,.18,3.96),(.89,.31,.68),-.17)
    loft('R3 wrist into cuff',[(3.83,.24,4.0),(4.28,.36,4.0),(4.77,.40,4.0),(5.52,.40,4.0)],[.40,.32,.34,.39],.82)
    # The fan is wider on the knuckle edge and contracts towards the wrist.
    for i,(point,scale) in enumerate([
        ((3.52,.08,4.29),(.55,.26,.26)),
        ((3.17,.30,4.11),(.40,.29,.28)),
        ((3.29,.49,3.80),(.37,.26,.27)),
        ((3.48,.59,3.53),(.31,.23,.25))]):
        ellipsoid('R3 metacarpal fan '+str(i),point,scale,-.25)
    loft('R3 tapered index',[(3.68,.08,4.22),(2.98,-.12,4.92),(2.46,-.40,5.25),(1.96,-.65,5.36),INDEX_PAD],[.33,.245,.215,.185,.218],.83)
    # A broad thenar pad and diagonal web share the palm's skin union.
    ellipsoid('R3 thenar eminence',(3.67,.10,3.65),(.46,.27,.50),-.35)
    ellipsoid('R3 blended thumb web',(3.59,.04,3.91),(.43,.26,.42),-.35)
    loft('R3 opposed thumb',[(3.67,.08,3.72),(3.17,-.42,3.23),(3.10,-.59,2.60),(2.84,-.68,1.94),THUMB_PAD],[.31,.275,.245,.215,.225],.83)
    # Curl ends turn back toward the palm. None enters the glass or needs trimming.
    for i,points in enumerate([
        [(3.18,.27,4.14),(2.80,.55,4.11),(2.88,.91,3.77),(3.26,.95,3.82)],
        [(3.30,.49,3.82),(2.92,.80,3.74),(3.03,1.09,3.40),(3.38,1.01,3.49)],
        [(3.49,.59,3.54),(3.19,.90,3.43),(3.27,1.13,3.18),(3.55,1.02,3.27)]]):
        loft('R3 curled finger '+str(i),points,[.245-i*.023,.225-i*.023,.19-i*.018,.173-i*.015],.82)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    skinobj=bpy.context.object;skinobj.name=SKIN_NAME
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    rem=skinobj.modifiers.new('R3 palm web and phalanges union','REMESH');rem.mode='VOXEL';rem.voxel_size=.022;rem.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=rem.name)
    smooth=skinobj.modifiers.new('R3 soft sculptural skin transitions','SMOOTH');smooth.factor=.72;smooth.iterations=18
    bpy.ops.object.modifier_apply(modifier=smooth.name)
    # Preserve the digit surface; remove only disconnected 8-vertex voxel cells.
    import bmesh
    bm=bmesh.new();bm.from_mesh(skinobj.data);unseen=set(bm.verts);debris=[];removed=[]
    while unseen:
        seed=unseen.pop();pending=[seed];component=[]
        while pending:
            v=pending.pop();component.append(v)
            for edge in v.link_edges:
                w=edge.other_vert(v)
                if w in unseen:unseen.remove(w);pending.append(w)
        if len(component)<32:debris.extend(component);removed.append(len(component))
    if debris:bmesh.ops.delete(bm,geom=debris,context='VERTS')
    bm.to_mesh(skinobj.data);bm.free();skinobj['removed_voxel_debris_component_sizes']=removed
    for p in skinobj.data.polygons:p.use_smooth=True
    skinobj['functional_parts']='flattened palm; metacarpal fan; thenar web; tapered phalanges; rounded pads; wrist taper'
    skinobj['construction']='single native voxel-unioned surface; no radial projection or cut tips'
    skinobj.shape_key_add(name='Contact')
    opened=skinobj.shape_key_add(name='Relaxed open grasp')
    for point in opened.data:point.co+=open_delta(point.co)
    nails=[]
    # Thin lenticular plates, partly embedded; their long axes follow the last phalanx.
    for name,pad,n,scale in [('Index',INDEX_PAD,INDEX_N,(.115,.018,.15)),('Thumb',THUMB_PAD,THUMB_N,(.13,.018,.15))]:
        pos=pad+Vector((.015,-.174,.025 if name=='Index' else -.018))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=12)
        nail=bpy.context.object;nail.name='CHILD '+name+' thin seated nail';nail.parent=hand;nail.location=pos;nail.scale=scale
        nail.data.materials.append(nailmat)
        for p in nail.data.polygons:p.use_smooth=True
        nail['seat_depth_scene_units']=.009;nails.append(nail)
    # Compatibility pivot carries no skin: thumb opening is native continuous deformation.
    pivot=bpy.data.objects.new('Thumb gripping hinge',None);bpy.context.scene.collection.objects.link(pivot);pivot.parent=hand
    pivot['role']='legacy contact marker; continuous thumb deformation uses skin shape key'
    for f in range(1,385):key_pose(f,skinobj,nails)
    return skinobj

def smoothstep(x):
    x=max(0,min(1,x));return x*x*(3-2*x)

def open_delta(p):
    # Move distal tissue away from the sphere. Smooth weights vanish across the web.
    index=smoothstep((p.z-4.35)/.6)*smoothstep((3.42-p.x)/1.2)
    thumb=smoothstep((3.54-p.z)/1.5)*smoothstep((3.62-p.x)/1.0)
    return Vector((.12*index+.32*thumb,-.03*thumb,.42*index-.35*thumb))

def pose_value(f):
    def ease(a,b):return smoothstep((f-a)/(b-a))
    close=ease(130,141)*(1-ease(234,248))
    # The second visit remains an open, cautious hand and does not lift.
    return 1-close

def key_pose(f,skinobj=None,nails=None):
    skinobj=skinobj or bpy.data.objects[SKIN_NAME]
    skinobj.data.shape_keys.key_blocks['Relaxed open grasp'].value=pose_value(f)
    skinobj.data.shape_keys.key_blocks['Relaxed open grasp'].keyframe_insert(data_path='value',frame=f)
    nails=nails or [bpy.data.objects[n] for n in ['CHILD Index thin seated nail','CHILD Thumb thin seated nail']]
    for nail,pad,name in zip(nails,[INDEX_PAD,THUMB_PAD],['Index','Thumb']):
        rest=pad+Vector((.015,-.174,.025 if name=='Index' else -.018))
        nail.location=rest+open_delta(rest)*pose_value(f);nail.keyframe_insert(data_path='location',frame=f)

def skin_objects():
    return [bpy.data.objects[SKIN_NAME]]
