"""Two lengths of tapered native Cycles strands, growing in loose tufts."""
import bpy, numpy as np
from mathutils import Vector
def down_shader(name,tint):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links;b=nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value=.82;b.inputs['Sheen Weight'].default_value=.52
    h=nodes.new('ShaderNodeHairInfo');r=nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=(*np.array(tint)*.45,1)
    r.color_ramp.elements[1].color=(*tint,1)
    mid=r.color_ramp.elements.new(.52);mid.color=(*np.array(tint)*.85,1)
    links.new(h.outputs['Intercept'],r.inputs[0])
    # A lighter bib shades to deep honey on the flanks. Keep the filament tips varied.
    tex=nodes.new('ShaderNodeTexCoord');sep=nodes.new('ShaderNodeSeparateXYZ')
    links.new(tex.outputs['Generated'],sep.inputs[0]);grad=nodes.new('ShaderNodeValToRGB')
    grad.color_ramp.elements[0].color=(.67,.38,.16,1);grad.color_ramp.elements[1].color=(1,.98,.88,1)
    links.new(sep.outputs['Z'],grad.inputs[0])
    blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.67
    links.new(r.outputs[0],blend.inputs[1]);links.new(grad.outputs[0],blend.inputs[2]);links.new(blend.outputs[0],b.inputs['Base Color'])
    links.new(r.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.39
    hair=nodes.new('ShaderNodeBsdfHairPrincipled');hair.parametrization='COLOR'
    links.new(blend.outputs[0],hair.inputs['Color']);hair.inputs['Roughness'].default_value=.51
    mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.16
    links.new(b.outputs[0],mix.inputs[1]);links.new(hair.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],nodes.get('Material Output').inputs['Surface'])
    return m
def normalized(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def groom(surface,materials,clusters,seed):
    rng=np.random.default_rng(seed)
    guides=normalized(rng.normal(size=(clusters,3)))
    mesh_scale=np.array(surface.scale)
    for layer,(count,lengths,widths) in enumerate(((10,(4.5,8.5),(.22,.45)),(8,(10,18),(.15,.34)))):
        guide=np.repeat(guides,count,axis=0);n=len(guide)
        radial=normalized(guide+rng.normal(0,.052,(n,3)))
        normal=normalized(radial/mesh_scale)
        start=radial*mesh_scale-.9*normal
        lay=normalized(normal*.68+np.array([-.13,-.08,-.94])+np.stack((.29*guide[:,0],np.zeros(n),np.zeros(n)),axis=1))
        tangent=normalized(np.cross(lay,np.array([0.,1.,0.])))
        curl=rng.uniform(-2.4,2.4,(n,1))*tangent
        length=rng.uniform(*lengths,(n,1))
        strand=np.stack([start,start+length*(normal*.28+lay*.07)+curl*.23,
                         start+length*lay*.71+curl,start+length*lay+curl*.77+np.array([0.,0.,-.7])],axis=1)
        h=bpy.data.hair_curves.new(surface.name+' soft down '+str(layer+1));h.add_curves([4]*n)
        h.attributes['position'].data.foreach_set('vector',(strand/mesh_scale).astype('f').ravel())
        radius=h.attributes.new('radius','FLOAT','POINT')
        # Blender scales the curve cross-section with its parent ellipsoid.
        rr=rng.uniform(*widths,(n,1))/mesh_scale.mean()*np.array([[.84,1.,.63,.045]])
        # Sparse front wisps reveal the directional photographic undercoat; thicker
        # silhouette clusters catch light where individual barbules should stand out.
        rr*= (1.12-.89*np.maximum(0,-normal[:,1])**1.3)[:,None]
        radius.data.foreach_set('value',rr.astype('f').ravel())
        o=bpy.data.objects.new(h.name,h);bpy.context.scene.collection.objects.link(o);o.parent=surface
        h.materials.append(materials[layer])
    return clusters*18


