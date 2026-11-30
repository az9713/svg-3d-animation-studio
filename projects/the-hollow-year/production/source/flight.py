"""Animate the original robin mesh, including its SVG-derived primary feathers."""
from mathutils import Matrix
def smooth(a,b,t):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)
def empty(name,loc):
    o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=loc
    o.empty_display_size=.13
    return o
flight=empty('Robin flight • path',bp)
torso=empty('Robin flight • breast pivot',(0,0,.18));torso.parent=flight
body.parent=torso;body.location=(0,0,-.18)
head.parent=torso;head.location=(-.137,0,.239)
legs.parent=flight;legs.location=(0,0,0)
# Same vertices throughout. Turn the folded flight feathers out from each shoulder.
rest=body.shape_key_add(name='Perched')
for f in range(202,257):
    lift=smooth(215,225,f)
    phase=2*pi*(f-215)/6.9
    flap=(.14+.92*cos(phase))*lift
    opening=smooth(215,226,f)
    if f<208:continue
    pose=body.shape_key_add(name='Wing stroke %03d'%f)
    for sign,wing_start,wing_end,primaries in wing_ranges:
        hinge=V((-.105,sign*.099,.333))
        for vi in range(wing_start,wing_end):
            q=rest.data[vi].co-hinge
            feather=next((idx for idx,(a,b) in enumerate(primaries) if a<=vi<b),None)
            spread=(feather-3)*.067 if feather is not None else 0
            # Scale along the long folded wing, then fan, pronate, and beat.
            q.x*=1+opening*(.79 if feather is not None else .48)
            if feather is not None:q.z*=1+.26*opening
            matrix=(Matrix.Rotation(sign*flap,3,'X') @ Matrix.Rotation(sign*(1.30+spread)*opening,3,'Z') @ Matrix.Rotation(sign*1.34*opening,3,'X'))
            pose.data[vi].co=hinge+matrix@q
    keys(pose,'value',[(f-1,0),(f,1)]+([(f+1,0)] if f<256 else []))
# A preparatory crouch, an impulse from the feet, then a shallow climb across the lens.
for f in range(199,272):
    yaw=1.25*smooth(200,216,f)-.65*smooth(218,236,f)
    crouch=.044*(smooth(202,210,f)-smooth(210,215,f))
    lift=smooth(213,221,f)
    flight_distance=0 if f<=213 else .118*((f-213)-2.7*(1-exp(-(f-213)/2.7)))
    # Frontward motion clears the trunk before the bird crosses to camera left.
    u=max(0,f-213)
    dx=-flight_distance*(.035+.785*smooth(218,239,f))
    dy=-flight_distance*(1.27-.68*smooth(220,243,f))
    dz=.24*(1-exp(-u/3.5))+.012*u+.026*sin((f-215)*2*pi/6.9)*lift
    flight.location=bp+V((dx,dy,dz))
    flight.keyframe_insert(data_path='location',frame=f)
    torso.rotation_euler=(.07*sin((f-215)*2*pi/6.9)*lift,-.24*lift+.09*smooth(200,211,f),yaw)
    torso.location=(0,0,.18-crouch)
    torso.keyframe_insert(data_path='location',frame=f);torso.keyframe_insert(data_path='rotation_euler',frame=f)
    legs.rotation_euler=(0,-.46*lift,yaw*lift)
    legs.scale=(1,1,1-crouch/.155-.37*lift)
    legs.location=(.045*lift*cos(yaw),.045*lift*sin(yaw),.10*lift)
    for prop in ('rotation_euler','scale','location'):legs.keyframe_insert(data_path=prop,frame=f)
flight['last_motion_frame']=271
