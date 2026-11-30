"""Fine detail pass after reviewing the first full-resolution seasonal renders."""
saved_rng=R.getstate()
R.seed(62053)
# A fracture face is fibrous and granular. Clumped humus projects from the flat cut.
B=Mesh()
for i in range(2600):
    a=U(0,T);t=U(.013,.965);j=t*11
    r=1-.012*t**3
    x,y=xy(r,a);outside=V((cos(a),sin(a),0))
    z=h(*xy(1,a))*(1-t)-.51*t
    patch=noise(V((x*3.1,y*3.1,z*4.3)))
    if patch<-.25:continue
    q=V((x,y,z))+outside*.003
    w=U(.005,.028)*(.9+patch);u=V((-sin(a),cos(a),0));v=V((0,0,1))
    rr=B.ring([q-u*w,q+v*w*.65,q+u*w*1.13,q-v*w*.80,q+outside*w*.63])
    for k in range(4):B.face([rr[k],rr[(k+1)%4],rr[4]],soil if i%7 else dark)
B.object('Peat • individual humus crumbs')
# Sorrel leaves are folded hearts with pale undersides. Tiny clusters interrupt the moss.
B=Mesh()
for cx,cy in [(-1.94,-.68),(-2.30,.37),(.19,.66),(.46,.83),(1.64,-1.24),(2.14,-.53),(-.50,-1.65)]:
    for j in range(17):
        x=cx+U(-.25,.25);y=cy+U(-.19,.19);z=h(x,y)
        if z<.32:continue
        p=V((x,y,z));q=p+V((U(-.025,.025),U(-.025,.025),U(.102,.20)))
        tube(B,[p,q],[.0038,.0021],stem,4)
        for k in range(3):
            a=T*k/3+j;L=U(.053,.086);d=V((cos(a),sin(a),U(.10,.32)))*L
            side=V((-sin(a),cos(a),0))*L
            blade(B,'leaf',q,d+side*.18,side*1.46,(0,0,.009),moss[1])
            blade(B,'leaf',q,d-side*.18,side*1.46,(0,0,.009),moss[1])
B.object('Wood sorrel • folded heart leaflets')
# Colonies of sporophytes on selected wet patches; stems carry drooping capsules.
B=Mesh()
for cx,cy in [(-1.98,-.83),(-2.49,-.20),(.48,-1.52),(1.67,-1.29),(.42,.56),(2.10,.1)]:
    for j in range(36):
        x=cx+U(-.24,.24);y=cy+U(-.15,.15);z=h(x,y)
        if z<.27:continue
        ht=U(.083,.19);p=V((x,y,z));q=p+V((U(-.025,.025),U(-.015,.02),ht))
        tube(B,[p,p+V((0,0,ht*.58)),q],[.0027,.0021,.0015],root,4)
        oval(B,q+V((.007,0,0)),(.014,.005,.006),autumn[2],7,4,0,-.42)
B.object('Moss sporophytes • amber capsules')
# Shrunk, interlocking bark plates and fine lichen scales break up wide smooth ridges.
B=Mesh();lich=material('Oak • grey shield lichen',(.09,.12,.081),(.35,.39,.25),27,.85,.006,True)
for i in range(1850):
    a=U(0,T);t=U(.05,.89);q=stump(a,t);n=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0));up=V((0,0,1))
    w=U(.007,.028);length=U(.037,.133);q+=n*.026
    if i%3==0 and sin(6*a+4*t)>.11:
        q+=n*.014;length=w*U(.7,1.8);m=lich
    else:m=dark if i%6==0 else bark
    rr=B.ring([q-side*w*.66,q-side*w+up*length*.52,q+up*length,q+side*w*.62+up*length*.67,q+side*w*.77+up*length*.18,q+n*.006+up*length*.48])
    for j in range(5):B.face([rr[j],rr[(j+1)%5],rr[5]],m)
B.object('Oak • lichen thalli and narrow secondary bark plates')
# Dark speckling and orange dorsal spots follow the newt's skin in local space.
newt=next(o for o in s.objects if o.name.startswith('07 • Red eft'))
B=Mesh()
for k in range(90):
    t=U(.18,.56);theta=U(.28,pi-.28);x=-.37+.92*t
    y=.064*sin(t*7)*t+.115*sin(t*5)*t*t
    w=.077*exp(-((t-.13)/.12)**2)+.069*exp(-((t-.37)/.22)**2)+.042*(1-t)+.002
    z=.025+.025*sin(pi*t)-.044*t*t;sz=U(.002,.006)
    oval(B,(x,y+w*cos(theta)*1.005,z+w*.66*sin(theta)*1.01),(sz*1.22,sz,sz*.59),dark,7,4)
for sign in (-1,1):
    for k in range(6):
        t=.22+.050*k;x=-.37+.92*t;y=.064*sin(t*7)*t+.115*sin(t*5)*t*t
        w=.077*exp(-((t-.13)/.12)**2)+.069*exp(-((t-.37)/.22)**2)+.042*(1-t)+.002
        theta=1.0;z=.025+.025*sin(pi*t)-.044*t*t+w*.66*sin(theta)
        c=(x,y+sign*w*cos(theta),z);oval(B,c,(.014,.011,.005),dark,9,5)
        oval(B,(x,c[1]+.001*sign,z+.003),(.009,.007,.004),autumn[0],9,5)
markings=B.object('Eft • speckling and paired dorsal ocelli');markings.parent=newt
R.setstate(saved_rng)
