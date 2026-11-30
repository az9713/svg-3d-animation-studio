# One continuous camera and a season clock shared by the set and weather.
def ease(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)

# A frost front traverses the pool from its sheltered bank.
nt=ice.node_tree
surface=nt.nodes.get("Material Output").inputs['Surface']
original=surface.links[0].from_socket
geo=node(nt,'ShaderNodeNewGeometry')
sep=node(nt,'ShaderNodeSeparateXYZ');plug(nt,geo.outputs['Position'],sep.inputs[0])
grain=node(nt,'ShaderNodeTexNoise');grain.inputs['Scale'].default_value=5.5
plug(nt,geo.outputs['Position'],grain.inputs['Vector'])
def scalar(op,first,second):
    n=node(nt,'ShaderNodeMath');n.operation=op
    for i,arg in enumerate((first,second)):
        if isinstance(arg,(float,int)):n.inputs[i].default_value=arg
        else:plug(nt,arg,n.inputs[i])
    return n.outputs[0]
edge=node(nt,'ShaderNodeValue');edge.label='Advancing ice from the east bank'
keys(edge.outputs[0],'default_value',[(1,-3.2),(264,-3.2),(301,-.61),(334,1.54),(355,3.2),(384,3.2)])
front=scalar('ADD',edge.outputs[0],scalar('ADD',sep.outputs['X'],scalar('MULTIPLY',grain.outputs[0],.40)))
width=scalar('MULTIPLY',front,3.2)
fade=node(nt,'ShaderNodeMixShader');plug(nt,width,fade.inputs[0])
plug(nt,node(nt,'ShaderNodeBsdfTransparent').outputs[0],fade.inputs[1]);plug(nt,original,fade.inputs[2]);plug(nt,fade.outputs[0],surface)

# Channel the newt into the pool before ice reaches its stone.
# Sample an analytic rounded rock profile along the body so the head leads the tail.
origin=newt.location.copy()
animal_meshes=(newt,markings)
for animal in animal_meshes:
    if not animal.data.shape_keys:animal.shape_key_add(name='Rest')
    rest=animal.data.shape_keys.reference_key
    prev=None
    for j in range(1,15):
        u=j/14;advance=1.44*u
        pose=animal.shape_key_add(name='Rock to water %02d'%j)
        for i,pt in enumerate(pose.data):
            co=rest.data[i].co
            # A foot, flank or tail segment follows its own offset from the rock crown.
            def profile(x):
                t=ease(.08,.80,-x)
                return origin.z+(.143-origin.z)*t-.14*ease(.72,1.26,-x)
            pt.co.z+=profile(co.x-advance)-profile(co.x)
            pt.co.y+=.048*sin(u*11-co.x*8)*sin(pi*u)*max(.15,min(1,(co.x+.4)))
        frame=185+5*j
        keys(pose,'value',[(frame-5,0),(frame,1)]+([(frame+5,0)] if j<14 else []))
    # Linear shape weights interpolate adjacent poses without overshoot.
    for layer in animal.data.shape_keys.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if 'Rock to water' in fc.data_path:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
for j in range(15):
    a=1.44*j/14
    newt.location=origin+V((-a*cos(.20),-a*sin(.20),0))
    newt.keyframe_insert(data_path='location',frame=185+5*j)
keys(head,'rotation_euler',[(1,(0,-.02,.16)),(58,(0,.09,-.11)),(114,(0,.01,-.27)),(173,(0,.12,.19)),(234,(0,.01,-.08))])

def make_instance(name,mesh):
    o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);return o
def straight(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def particle_template(name,mesh):
    o=mesh.object(name);data=o.data;bpy.data.objects.remove(o,do_unlink=True);return data
B=Mesh();tube(B,[(0,0,0),(-.009,.003,.108)],[.0035,.0015],slick,5);drop=particle_template('Raindrop',B)
B=Mesh();oval(B,(0,0,0),(.012,.010,.015),snowmat,7,4);flake=particle_template('Ice crystal',B)
wavelet=material('Rain impact • meniscus',(.035,.087,.083),(.12,.21,.20),6,.12,.001)
B=Mesh()
for i in range(36):
    a=T*i/36;b=T*(i+1)/36
    B.face(B.ring([(cos(a),sin(a),0),(cos(b),sin(b),0),(.95*cos(b),.95*sin(b),.008),(.95*cos(a),.95*sin(a),.008)]),wavelet)
ring=particle_template('Drop ring',B)
# Each particle collapses at impact and returns above the set at zero size.
for is_snow,n in [(False,128),(True,147)]:
    for i in range(n):
        x,y=xy(sqrt(R.random())*.95,U(0,T))
        if (x-sx)**2+(y-sy)**2<.63:continue
        land=max(h(x,y),.184)+.01
        on_pool=h(x,y)<.13
        height=U(1.55,3.45);speed=R.randrange(45,75) if is_snow else R.randrange(9,16)
        first=(R.randrange(259,340) if is_snow else R.randrange(67,124))
        last=(384 if is_snow else R.randrange(167,210))
        o=make_instance('Drifting snow' if is_snow else 'Summer shower',flake if is_snow else drop)
        r=make_instance('Expanding impact ring',ring) if on_pool and not is_snow else None
        if r:
            r.location=(x,y,.193)
            keys(r,'scale',[(1,(0,0,0))])
        size=U(.60,1.35);wind=U(-.26,.32) if is_snow else .19;start=first
        while start<=last:
            dur=speed;end=start+dur
            for t in (0,.25,.5,.75,1):
                q=1-t
                pos=(x+wind*q+(.14*q*sin(t*4+i) if is_snow else 0),y+.041*q,land+height*q)
                keys(o,'location',[(start+t*dur,pos)])
            keys(o,'scale',[(start,(0,)*3),(start+2,(size,)*3),(end-1,(size,)*3),(end,(0,)*3)])
            if r:
                broad=U(.07,.18)
                keys(r,'scale',[(end,(0,)*3),(end+3,(broad*.34,broad*.34,.13)),(end+11,(broad,broad,.012)),(end+13,(0,)*3)])
            start=end+(R.randrange(3,13) if is_snow else R.randrange(5,15))
        straight(o)

# One dolly arc. Radius, elevation and aim change continuously with the camera.
def photography():
    d=bpy.data.cameras.new('42 mm macro');cam=bpy.data.objects.new('Year-long dolly',d)
    s.collection.objects.link(cam);s.camera=cam
    d.lens=42;d.dof.use_dof=True;d.dof.aperture_fstop=3.4;d.dof.aperture_blades=8
    for f in range(1,385):
        t=(f-1)/383
        angle=.40-.75*(.7*t+.3*ease(0,1,t))
        push=sin(pi*t)**2
        radius=9.38-1.62*push
        z=5.04-1.58*push-.20*sin(T*t)
        cam.location=(sin(angle)*radius,-cos(angle)*radius,z)
        look=V((-.03+.13*sin(T*t)-.21*ease(.68,.94,t),.01,.60+.18*ease(.63,.91,t)))
        direction=look-cam.location
        cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
        d.dof.focus_distance=direction.length
        cam.keyframe_insert(data_path='location',frame=f)
        cam.keyframe_insert(data_path='rotation_euler',frame=f)
        d.dof.keyframe_insert(data_path='focus_distance',frame=f)
    for fr,label in [(1,'Anemones'),(118,'Summer shower'),(226,'Copper leaves'),(348,'Snow')]:
        s.timeline_markers.new(label,frame=fr)
photography()
