"""Film-private, executable fixed-contact reblock. Units metres / frames at 24 fps.

Anatomical RIGHT = raw -1; LEFT = raw +1. A contact is fixed in world
position AND heading until release. Scenery is changed once at construction.
"""
import math

RUNG_Z = [-2.3, -2.0, -1.7, -1.4, -1.1, -.8, -.5, -.2]
LEG_LENGTH = .54
FLOOR_Z = -2.65
INITIAL = {-1: (1.70, 1.05, -2.55), 1: (1.34, 1.05, -2.55)}
# side, release, settle, ankle position, heading, actual support name
STEPS = []
for i, z in enumerate(RUNG_Z):
    side = 1 if i % 2 == 0 else -1
    STEPS.append((side, 260 + i*7, 267+i*7,
                  (1.52-side*.18, 1.05, z+.135), math.pi, 'R6 rung %02d'%i))
STEPS += [
    (1,316,330,(.32,1.05,.10),math.pi,'Fixed stage plank'),
    (-1,330,344,(.65,.55,.10),math.pi,'Fixed stage plank'),
    (-1,344,354,(.25,.40,.10),math.pi/2,'Fixed stage plank'),
    (1,354,366,(.65,.80,.10),0.,'Fixed stage plank'),
    (-1,366,378,(.32,.80,.10),0.,'Fixed stage plank'),
]

def smooth(t):
    t=max(0.,min(1.,t)); return t*t*(3-2*t)

def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))

def curve(f, keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if f<=b:return v+(w-v)*smooth((f-a)/(b-a))
    return keys[-1][1]

def foot(f, side):
    pos=INITIAL[side]; yaw=math.pi; support='Understage floor'
    for s,a,b,target,heading,surface in STEPS:
        if s!=side:continue
        if f<=a:return dict(position=pos,yaw=yaw,support=support,phase='stance')
        if f<b:
            t=(f-a)/(b-a)
            # Withdraw from the rung before rising past the next solid rung.
            if target[2]<0:
                if t<.24: p=mix(pos,(pos[0],.68,pos[2]+.09),smooth(t/.24))
                elif t<.76:p=mix((pos[0],.68,pos[2]+.09),(target[0],.68,target[2]+.12),smooth((t-.24)/.52))
                else:p=mix((target[0],.68,target[2]+.12),target,smooth((t-.76)/.24))
            elif a==316:
                # Clear the top tread/rail before traversing the deck edge.
                if t<.22:p=mix(pos,(pos[0],.68,pos[2]+.09),smooth(t/.22))
                elif t<.42:p=mix((pos[0],.68,pos[2]+.09),(pos[0],.68,.40),smooth((t-.22)/.20))
                elif t<.72:p=mix((pos[0],.68,.40),(.32,.68,.40),smooth((t-.42)/.30))
                else:p=mix((.32,.68,.40),target,smooth((t-.72)/.28))
            else:
                p=mix(pos,target,smooth(t));p=(p[0],p[1],p[2]+.32*math.sin(math.pi*t)**2)
            return dict(position=p,yaw=yaw+(heading-yaw)*smooth(t),support=None,phase='swing',release=a,settle=b)
        pos=target;yaw=heading;support=surface
    return dict(position=pos,yaw=yaw,support=support,phase='stance')

def root(f):
    if f<=316:
        # Follow the lower supporting ankle; a smoothed mean avoids support-switch jumps.
        z=(foot(f,-1)['position'][2]+foot(f,1)['position'][2])*.5-.43
        # Prior to the climb, a low working stance is reachable on the true floor.
        return (1.52,.60,z), math.pi
    x=curve(f,[(316,1.52),(324,1.10),(330,1.05),(344,.485),(378,.485),(384,.485)])
    y=curve(f,[(316,.60),(330,.70),(344,.80),(384,.80)])
    z=curve(f,[(316,-.645),(324,-.35),(330,-.35),(344,-.16),(354,-.05),(378,0),(384,0)])
    yaw=curve(f,[(316,math.pi),(344,math.pi),(354,math.pi/2),(366,.15),(378,0),(384,0)])
    return (x,y,z),yaw

def limb(f,side):
    """Exact equal-link two-bone IK; raising on unreachable targets is prohibited."""
    r,yaw=root(f); p=foot(f,side); ankle=p['position']
    hip=(r[0]+side*.16*math.cos(yaw),r[1]+side*.16*math.sin(yaw),r[2]+1.13)
    d=tuple(b-a for a,b in zip(hip,ankle));length=math.sqrt(sum(x*x for x in d))
    if length>2*LEG_LENGTH+1e-8:raise ValueError('unreachable f=%s side=%s d=%s'%(f,side,length))
    axis=tuple(v/length for v in d);toe=(math.sin(p['yaw']),-math.cos(p['yaw']),0.)
    dot=sum(a*b for a,b in zip(toe,axis));pole=tuple(a-dot*b for a,b in zip(toe,axis));pl=math.sqrt(sum(v*v for v in pole))
    height=math.sqrt(max(0.,LEG_LENGTH**2-length**2/4))
    knee=tuple((a+b)*.5+c/pl*height for a,b,c in zip(hip,ankle,pole))
    return hip,knee,ankle

if __name__=='__main__':
    worst=(0,None)
    for i in range(8,3073):
        f=i/8
        for side in (-1,1):
            h,k,a=limb(f,side);d=math.dist(h,a)
            if d>worst[0]:worst=(d,(f,side))
    print('REACH_OK',worst)
