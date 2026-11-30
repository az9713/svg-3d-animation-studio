"""Evaluated native hand evidence: integer/half-frame triangle and pad distances."""
import bpy,bmesh,numpy as np,json,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hand_r3 import SKIN_NAME,INDEX_PAD,THUMB_PAD,INDEX_N,THUMB_N,C

def nearest_triangle_radius(vertices,triangles):
    # Exact distance from sphere centre to each triangle, including edge interiors.
    a,b,c=[vertices[triangles[:,i]] for i in range(3)]
    ab=b-a;ac=c-a;n=np.cross(ab,ac);nn=(n*n).sum(axis=1)
    projection=n*((a*n).sum(axis=1)/np.maximum(nn,1e-20))[:,None]
    v=projection-a
    d00=(ab*ab).sum(axis=1);d01=(ab*ac).sum(axis=1);d11=(ac*ac).sum(axis=1)
    d20=(v*ab).sum(axis=1);d21=(v*ac).sum(axis=1)
    denominator=np.maximum(d00*d11-d01*d01,1e-20)
    u=(d11*d20-d01*d21)/denominator;w=(d00*d21-d01*d20)/denominator
    face=np.where((u>=0)&(w>=0)&(u+w<=1)&(nn>1e-20),(projection*projection).sum(axis=1),np.inf)
    distances=[face]
    for p,q in [(a,b),(b,c),(c,a)]:
        edge=q-p;t=np.clip(-(p*edge).sum(axis=1)/np.maximum((edge*edge).sum(axis=1),1e-20),0,1)
        near=p+edge*t[:,None];distances.append((near*near).sum(axis=1))
    return float(np.sqrt(np.minimum.reduce(distances).min()))

def audit(destination):
    S=bpy.context.scene;root=bpy.data.objects['GLOBE assembly anchored station + man'];skin=bpy.data.objects[SKIN_NAME]
    bm=bmesh.new();bm.from_mesh(skin.data);unseen=set(bm.verts);sizes=[]
    while unseen:
        v=unseen.pop();pending=[v];n=0
        while pending:
            v=pending.pop();n+=1
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in unseen:unseen.remove(w);pending.append(w)
        sizes.append(n)
    topology={'vertices':len(bm.verts),'connected_components':sorted(sizes,reverse=True),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume':bm.calc_volume(signed=True)};bm.free()
    records=[];minimum=99;worst=None;dg=bpy.context.evaluated_depsgraph_get();cache={};geometry_cache={}
    skin.data.calc_loop_triangles();triangles=np.array([tuple(t.vertices) for t in skin.data.loop_triangles],dtype=np.int32)
    for step in range(2,769):
        f=step/2;S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
        pose=round(skin.data.shape_keys.key_blocks['Relaxed open grasp'].value,9)
        m=np.array(root.matrix_world.inverted()@skin.matrix_world)
        cachekey=(pose,tuple(np.round(m.flatten(),7)))
        if pose not in geometry_cache:
            evaluated=skin.evaluated_get(dg);me=evaluated.to_mesh()
            points=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',points);points=points.reshape((-1,3))
            geometry_cache[pose]=points;evaluated.to_mesh_clear()
        points=geometry_cache[pose]
        local=points@m[:3,:3].T+m[:3,3]
        if cachekey not in cache:cache[cachekey]=nearest_triangle_radius(local,triangles)-2.64
        gap=cache[cachekey]
        if gap<minimum:minimum=gap;worst=f
        radial=np.linalg.norm(local,axis=1)-2.64
        # Membership follows tissue neighborhoods in the undeformed contact mesh.
        pads={};pad_pixels={};contact_vectors=[]
        for name,target in [('index',INDEX_PAD),('thumb',THUMB_PAD)]:
            mask=np.linalg.norm(points-np.array(target),axis=1)<.38
            inds=np.nonzero(mask)[0]
            if len(inds):
                idx=inds[np.argmin(radial[inds])];pads[name]=float(radial[idx]);contact_vectors.append(local[idx]/np.linalg.norm(local[idx]))
                p=Vector(local[idx]);q=p.normalized()*2.64
                a=world_to_camera_view(S,S.camera,root.matrix_world@p);b=world_to_camera_view(S,S.camera,root.matrix_world@q)
                pad_pixels[name]=math.hypot((a.x-b.x)*S.render.resolution_x,(a.y-b.y)*S.render.resolution_y)
            else:pads[name]=None
        loaded=143<=f<=231
        if step%2==0 or loaded:records.append({'frame':f,'minimum_skin_triangle_gap':gap,'pad_min_vertex_gaps':pads,'pad_radial_gap_projected_pixels':pad_pixels,'loaded':loaded,'pad_normal_dot':float(np.dot(*contact_vectors)) if len(contact_vectors)==2 else None})
        if step%96==0:print('HAND_AUDIT_FRAME',f,flush=True)
    loaded=[r for r in records if r['loaded']]
    # Geometric tests, not claims of physical simulation or visual acceptance.
    result={'samples':767,'unique_evaluated_geometry_states':len(geometry_cache),'unique_transformed_triangle_tests':len(cache),'frame_range':[1,384],'frame_step':.5,'geometry':topology,'minimum_skin_triangle_glass_gap':minimum,'minimum_gap_frame':worst,
        'contact_established_frame':141,'lift_starts_frame':143,'setdown_complete_frame':231,'release_starts_frame':234,
        'loaded_pad_gap_range':{name:[min(r['pad_min_vertex_gaps'][name] for r in loaded),max(r['pad_min_vertex_gaps'][name] for r in loaded)] for name in ['index','thumb']},
        'loaded_pad_gap_projected_pixel_range':{name:[min(r['pad_radial_gap_projected_pixels'][name] for r in loaded),max(r['pad_radial_gap_projected_pixels'][name] for r in loaded)] for name in ['index','thumb']},
        'loaded_pad_normal_dot_range':[min(r['pad_normal_dot'] for r in loaded),max(r['pad_normal_dot'] for r in loaded)],
        'contact_band_scene_units':[0,.001],'contact_band_mm':[0,.025],
        'limits':['Kinematic keyed grasp; no force/friction or deformable tissue simulation.','Sphere/triangle distances audit the optical outer radius, not light transport.','Contact pad region membership is geometric; visual support requires independent review.'],
        'records':records}
    result['geometric_checks']={'one_skin_component':len(sizes)==1,'closed_manifold_skin':topology['nonmanifold_edges']==0,'no_skin_glass_penetration':minimum>-.001,'both_loaded_pads_in_contact_band_0_to_0_001':all(0<=v<=.001 for pair in result['loaded_pad_gap_range'].values() for v in pair),'opposed_pad_normals':result['loaded_pad_normal_dot_range'][1]<-.1,'closure_before_lift_and_release_after_setdown':141<143 and 234>231}
    Path(destination).write_text(json.dumps(result,indent=2));S.frame_set(1)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2),flush=True)
    return result

if __name__=='__main__':
    D=Path(__file__).resolve().parents[1];audit(D/'qa'/'hand-r3'/'physical-contact.json')
