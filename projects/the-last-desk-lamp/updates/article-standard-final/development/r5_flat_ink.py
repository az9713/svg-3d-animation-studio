"""Source-editable analytic printed rules on the real right leaf. No added surface."""
letterpress_rules=[{'x':.93,'y':.32+i*.15,'width':1.22-(i%3)*.09,'height':.018} for i in range(7)]
leaf_object=next(o for o in book.children if o.name.startswith('Top printed leaf') and o.location.x>0)
original_leaf_material=leaf_object.data.materials[0]
printed_leaf_material=original_leaf_material.copy();printed_leaf_material.name='Right page paper with integral flat letterpress ink';leaf_object.data.materials[0]=printed_leaf_material
leaf_object['editable_letterpress_rules']=json.dumps(letterpress_rules)
leaf_object['ink_construction']='Analytic pigment on actual top leaf surface; no raised bar, image texture, image plane or collision exemption'
for obj in list(book.children):
    if obj.name.startswith('Letterpress lines'):bpy.data.objects.remove(obj,do_unlink=True)

def add_flat_letterpress(material):
    nodes=material.node_tree.nodes;links=material.node_tree.links;shader=nodes['Principled BSDF']
    base=shader.inputs['Base Color'].links[0].from_socket
    coordinates=nodes.new('ShaderNodeTexCoord');coordinates.object=book;coordinates.label='Exact book-local vector print coordinates'
    xyz=nodes.new('ShaderNodeSeparateXYZ');links.new(coordinates.outputs['Object'],xyz.inputs[0])
    def mathnode(operation,a,b=None):
        node=nodes.new('ShaderNodeMath');node.operation=operation
        if hasattr(a,'is_output'):links.new(a,node.inputs[0])
        else:node.inputs[0].default_value=a
        if b is not None:
            if hasattr(b,'is_output'):links.new(b,node.inputs[1])
            else:node.inputs[1].default_value=b
        return node.outputs[0]
    combined=None
    for i,r in enumerate(letterpress_rules):
        mx=mathnode('LESS_THAN',mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['X'],r['x'])),r['width']/2)
        my=mathnode('LESS_THAN',mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['Y'],r['y'])),r['height']/2)
        mask=mathnode('MULTIPLY',mx,my);combined=mask if combined is None else mathnode('MAXIMUM',combined,mask)
    combined=mathnode('MULTIPLY',combined,mathnode('GREATER_THAN',xyz.outputs['Z'],.14749))
    mix=nodes.new('ShaderNodeMixRGB');mix.label='Flat printed brown ink, editable seven vector rules';mix.blend_type='MIX'
    links.new(combined,mix.inputs[0]);links.new(base,mix.inputs[1]);mix.inputs[2].default_value=rgb('#92704b');links.new(mix.outputs[0],shader.inputs['Base Color'])
    material['print_definition']=json.dumps(letterpress_rules)

# The original shared pipeline adds paper relief after this film-local compiler.
# Decorate that original operation so ink overlays its resulting paper color,
# rather than replacing paper shading or editing shared tools.
_original_surface_detail_r5=surface_detail
def surface_detail(material,*args,**kwargs):
    result=_original_surface_detail_r5(material,*args,**kwargs)
    if material==original_leaf_material:
        _original_surface_detail_r5(printed_leaf_material,*args,**kwargs)
        add_flat_letterpress(printed_leaf_material)
    return result
