# Continued in the builder's namespace.
sx,sy=-1.24,.50
base=h(sx,sy)-.07
def stump(a,t):
    r=.51+.20*(1-t)**3+.10*sin(5*a+.3)*(1-t)**2+.041*sin(13*a+t*2)+.039*cos(7*a-.5+t)+.045*sin(a*3)
    return V((sx+r*cos(a)-.12*t,sy+.92*r*sin(a)+.035*t,base+t*(1.45+.20*sin(3*a)+.16*sin(9*a+.3)+.19*cos(17*a))))
B=Mesh();last=None
for j in range(19):
    t=j/18;rr=B.ring([stump(T*i/120,t) for i in range(120)])
    if last:B.link(last,rr,bark)
    last=rr
for fac,down,m in [(.84,.06,sap),(.73,.17,sap),(.67,.52,bark),(.62,1.02,dark),(.05,1.08,dark)]:
    rr=B.ring([V((sx-.12+(stump(T*i/120,1).x-sx+.12)*fac,sy+.035+(stump(T*i/120,1).y-sy-.035)*fac,stump(T*i/120,1).z-down)) for i in range(120)])
    B.link(last,rr,m);last=rr
B.face(last,dark)
for i in range(175):
    a=T*i/175;start=U(.02,.38);end=U(.72,1.01);width=U(.012,.042);old=None
    for j in range(10):
        t=start+(end-start)*j/9;aa=a+.028*sin(t*5+i*.7);q=stump(aa,t);offset=V((cos(aa),sin(aa),0));side=V((-sin(aa),cos(aa),0))
        w=width*(.1+.90*sin(pi*j/9)**.54)
        rr=B.ring([q+offset*.007-side*w,q+offset*U(.022,.055),q+offset*.006+side*w])
        if old:
            for k in range(2):B.face([old[k],rr[k],rr[k+1],old[k+1]],bark if i%9 else sap)
        old=rr
for i in range(98):
    a=U(0,T);q=stump(a,U(.84,.98));w=U(.009,.044);z=U(.06,.29)
    tube(B,[q,q+V((0,0,z*.6)),q+V((-.028,0,z))],[w,w*.52,.0006],sap,5)
B.object('05 • Hollow oak, split sapwood and raised bark scales')
B=Mesh()
for i in range(15):
    a=T*i/15+U(-.1,.1);L=U(.70,1.38);points=[];rads=[]
    for j in range(12):
        t=j/11;aa=a+.19*sin(t*4+i)*t;dist=.29+L*t;x=sx+dist*cos(aa);y=sy+dist*sin(aa)
        points.append((x,y,h(x,y)+.31*(1-t)**2+.015));rads.append(.18*(1-t)**1.4+.008)
    tube(B,points,rads,bark,11)
B.object('Oak buttress roots • terrain anchored')
# Moss which creeps vertically up the trunk in moist patches
B=Mesh()
for i in range(1900):
    a=U(0,T);t=R.random()**1.8*.79
    if sin(5*a+7*t)+.6*sin(11*a-t)<.22:continue
    p=stump(a,t);n=V((cos(a),sin(a),0));z=V((0,0,1));side=n.cross(z)
    for j in range(3):
        off=side*U(-.035,.035)+z*U(-.026,.026);w=U(.009,.024)
        q=p+n*.023+off;v=B.ring([q-side*w,q+n*U(.023,.07)+z*.019,q+side*w,q+z*w]);B.face(v,R.choice(moss))
B.object('Oak fissure colonies')
B=Mesh()
for ci,(x,y,k,sz) in enumerate([(1.08,.90,18,1.23),(2.08,.50,13,.81),(-2.20,.18,12,.71),(-.07,1.51,12,.72),(-2.05,-.86,9,.44),(.0,-1.64,8,.33),(2.26,-.44,8,.46)]):
    z=h(x,y)
    for j in range(k):
        a=T*j/k+U(-.2,.2);l=U(.63,1.15)*sz;H=U(.42,.97)*sz
        fwd=V((cos(a),sin(a),0));lat=V((-sin(a),cos(a),0))
        def fp(t):return V((x,y,z))+fwd*(l*t**1.27)+V((0,0,H*(1.9*t-.98*t*t)+.14*sz*sin(pi*t)))
        tube(B,[fp(n/12) for n in range(13)],[sz*(.012*(1-n/12)+.002) for n in range(13)],stem,5)
        for n in range(1,18):
            t=n/19
            for sign in (-1,1):
                u=t+.009*(sign==1);p=fp(u);w=sz*(.030+.15*sin(pi*t)**.72)*(1-.40*t)*U(.89,1.08)
                d=lat*sign*w+fwd*(.035+u*.056)*sz+V((0,0,.025*sz*(1-t)))
                blade(B,'pinna',p,d*1.12,fwd*w*1.72,V((0,0,w*.14)),fern)
B.object('06 • Lady ferns, SVG-cut pinnae and tapered rachises')
# Spring anemones. Each stem grows from the bank; each petal opens on the receptacle.
B=Mesh();flower_heads=[]
for i in range(52):
    cx,cy=R.choice([(-1.79,-.66),(-2.34,-.35),(.31,.79),(1.99,-.77),(.41,-1.56)])
    x=cx+U(-.42,.42);y=cy+U(-.25,.25);z=h(x,y)
    if z<.29 or (x/3.32)**2+(y/2.45)**2>.94:continue
    ht=U(.19,.43);lean=V((U(-.05,.06),U(-.04,.06),0));foot=V((x,y,z));top=foot+lean+V((0,0,ht))
    tube(B,[foot,foot+lean*.26+V((0,0,ht*.52)),top],[.012,.009,.006],stem,6)
    for j in range(3):
        a=T*j/3+i;d=V((cos(a)*.11,sin(a)*.11,.047))
        blade(B,'pinna',foot+V((0,0,ht*.48)),d,V((-sin(a)*.14,cos(a)*.14,0)),V((0,0,.016)),fern)
    C=Mesh();sz=U(.073,.13);phase=U(0,T)
    for j in range(R.choice([6,7])):
        a=phase+j*T/6.5;d=V((cos(a)*sz,sin(a)*sz,.038+.028*sin(a)))
        blade(C,'petal',(0,0,0),d,(-sin(a)*sz*1.55,cos(a)*sz*1.55,0),(0,0,-.011),petal)
    for j in range(12):
        a=j*2.4;r=sz*.22*sqrt(j/12);oval(C,(r*cos(a),r*sin(a),.014+U(0,.013)),(.009,.009,.012),pollen,6,4)
    o=C.object('Anemone corolla');o.location=top
    keys(o,'scale',[(1,(.36,.36,.65)),(int(U(47,84)),(1,1,1)), (81+i%13,(.97,.97,.98)),(117+i%19,(.06,.06,.18))]);flower_heads.append(o)
o=B.object('Spring anemone stems')
B=Mesh()
for i in range(33):
    cx,cy=R.choice([(-1.47,-.29),(-2.03,.15),(.68,.65),(2.17,-.18)])
    x=cx+U(-.28,.28);y=cy+U(-.21,.21);z=h(x,y)
    if z<.25:continue
    ht=U(.09,.41);r=ht*U(.27,.58);p=V((x,y,z-.014));top=p+V((U(-.035,.035),0,ht))
    tube(B,[p,p+V((.013,0,ht*.5)),top],[r*.22,r*.13,r*.16],gill,9)
    old=None
    for rad,hei,m in [(0,-.12,gill),(.95,-.12,gill),(1,.01,cap),(.83,.32,cap),(.46,.66,cap),(.02,.76,cap)]:
        rr=B.ring([top+V((r*rad*cos(T*j/28),r*rad*sin(T*j/28),r*(hei+.033*sin(j*2.8+i)*rad))) for j in range(28)])
        if old:B.link(old,rr,m)
        old=rr
    for j in range(22):
        d=V((cos(T*j/22),sin(T*j/22),0));tube(B,[top+d*r*.16-V((0,0,r*.13)),top+d*r*.89-V((0,0,r*.135))],[.004,.001],gill,4)
B.object('Honeycaps • caps, stipes and radial gills')
for i in range(255):
    B=Mesh()
    x,y=xy(sqrt(R.random())*.95,U(0,T));z=h(x,y)
    if z<.22 or (x-sx)**2+(y-sy)**2<.42:continue
    a=U(0,T);l=U(.12,.32);p=V((x,y,z+.055));d=V((l*cos(a),l*sin(a),h(x+l*cos(a),y+l*sin(a))-z));lat=V((-sin(a)*l,cos(a)*l,0))
    blade(B,'oak',p,d,lat,(0,0,.029),R.choice(autumn))
    tube(B,[p-d*.12,p,p+d*.75+V((0,0,.021))],[.003,.004,.0015],sap,4)
    if i%3 and i%17:continue
    for vi in range(len(B.v)):B.v[vi]=V(B.v[vi])-p
    o=B.object('Lobed oak leaf');o.location=p
    if i%17==0:continue
    # Start high outside the view, flutter down, and keep the landed pose.
    leaf_rng=random.Random(i+117)
    start=leaf_rng.randrange(154,241);duration=leaf_rng.randrange(38,62)
    for j in range(15):
        t=j/14;q=1-t
        o.location=p+V((q*(.46*sin(7*t+i)+.38),q*.26*cos(6*t+i),q*5.9))
        o.rotation_euler=(q*.90*sin(8*t+i),q*.82*cos(9*t+i),q*1.7)
        o.keyframe_insert(data_path='location',frame=start+t*duration)
        o.keyframe_insert(data_path='rotation_euler',frame=start+t*duration)
# Animate the newt breathing and investigating the pool. Belly and feet meet the rock.
B=Mesh();spine=[]
for i in range(28):
    t=i/27;x=-.37+.92*t;y=.064*sin(t*7)*t+.115*sin(t*5)*t*t
    width=.077*exp(-((t-.13)/.12)**2)+.069*exp(-((t-.37)/.22)**2)+.042*(1-t)+.002
    zz=.025+.025*sin(pi*t)-.044*t**2
    rr=B.ring([(x,y+width*cos(T*j/18),zz+width*.66*sin(T*j/18)) for j in range(18)])
    if spine:B.link(spine,rr,eftmat)
    spine=rr
oval(B,(-.319,0,.034),(.116,.098,.063),eftmat,28,15,.04)
for x in (-.26,-.02):
    for sign in (-1,1):
        a=V((x,sign*.051,.023));b=a+V((.048,sign*.069,-.007));c=b+V((-.056,sign*.039,-.039))
        tube(B,[a,b,c],[.027,.021,.012],eftmat,8)
        for k in range(4):
            end=c+V((-.044+.009*k,sign*(k-1.5)*.017,-.004))
            tube(B,[c,end],[.008,.002],eftmat,5)
for sign in (-1,1):
    oval(B,(-.351,sign*.079,.057),(.025,.019,.022),eftmat,14,8)
    oval(B,(-.355,sign*.091,.060),(.015,.009,.014),eye,12,7)
    for j in range(12):
        x=-.15+j*.034;oval(B,(x,sign*(.058-.002*j),.071-.002*j),(.012,.009,.008),dark,7,4)
o=B.object('07 • Red eft, four feet and individual digits');o.location=(rock[0],rock[1],rz+.182);o.rotation_euler.z=.20
o.shape_key_add(name='Rest')
swish=o.shape_key_add(name='Tail follows the rain')
for pt in swish.data:
    t=max(0,min(1,(pt.co.x-.02)/.52))
    pt.co.y+=.15*t*t
keys(swish,'value',[(1,.1),(96,.2),(119,.9),(156,.04),(186,.66),(239,.22),(287,.45)])
keys(o,'scale',[(97,(1,1,1)),(125,(1,1.035,1.04)),(157,(1,1,1)),(192,(1,1.025,1.03))])
# Robin perched on a broken lateral twig, feet wrap the same branch at all times.
B=Mesh();branch=[(sx+.19,sy+.02,base+.80),(sx+.56,sy-.03,base+1.10),(sx+.91,sy-.09,base+1.25),(sx+1.21,sy-.12,base+1.27)]
tube(B,branch,[.14,.085,.048,.012],bark,12);B.object('Oak • winter perch')
bp=V(branch[2]);B=Mesh()
for footx in (-.055,.070):
    for sign in (-1,1):
        a=V((footx,sign*.081,.155));c=V((footx+.032,sign*.045,.045))
        tube(B,[a,c],[.016,.010],beak,7)
        for j in (-1,0,1):
            tube(B,[c,c+V((.017*j,sign*.034,-.021)),c+V((.021*j,sign*.038,-.052))],[.010,.007,.003],beak,5)
legs=B.object('Robin • hooked toes');legs.location=bp
B=Mesh()
oval(B,(0,0,.265),(.245,.153,.193),birdback,32,20,0,-.39)
oval(B,(-.065,-.022,.235),(.167,.143,.151),birdcream,28,18,0,-.31)
wing_ranges=[]
for sign in (-1,1):
    wing_start=len(B.v);primaries=[]
    oval(B,(.045,sign*.109,.29),(.195,.058,.104),birdback,24,15,0,-.32)
    for j in range(7):
        p=V((-.039+.013*j,sign*(.154+.006*sin(j*.50)),.343-.016*j))
        feather_start=len(B.v)
        blade(B,'feather',p,(.285-.013*j,sign*.006,-.115-.006*j),(0,0,.12),(0,sign*.009,.009),birdwing)
        primaries.append((feather_start,len(B.v)))
    wing_ranges.append((sign,wing_start,len(B.v),primaries))
for j in range(6):
    p=V((.125,(j-2.5)*.018,.224));blade(B,'feather',p,(.294,(j-2.5)*.019,-.08),(0,.15,0),(0,0,.01),birdwing)
body=B.object('European robin • mantle, belly and folded remiges');body.location=bp
B=Mesh()
oval(B,(0,0,0),(.153,.144,.151),birdback,32,20)
oval(B,(-.084,-.007,-.048),(.105,.133,.123),birdred,30,18)
for sign in (-1,1):
    oval(B,(-.061,sign*.121,.033),(.035,.014,.032),birdcream,18,10)
    oval(B,(-.063,sign*.132,.034),(.028,.013,.027),eye,19,11)
    oval(B,(-.074,sign*.143,.044),(.007,.003,.007),snowmat,9,5)
tube(B,[(-.126,0,-.002),(-.196,0,-.003),(-.272,0,-.013)],[.037,.025,.001],beak,9)
head=B.object('European robin • turning head');head.location=bp+V((-.137,0,.419))
keys(head,'rotation_euler',[(289,(0,.07,-.12)),(317,(0,.13,-.08)),(331,(0,-.08,.43)),(354,(0,-.06,.39)),(380,(0,.04,.10))])
