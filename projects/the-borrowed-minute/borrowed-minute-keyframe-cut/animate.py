"""Local photo-puppet animation. All coordinates are in reference-image pixels."""
from pathlib import Path
import math, sys, subprocess
import cv2 as cv
import numpy as np
from rig_shapes import *

D = Path(__file__).resolve().parent
W,H = 1280,720
S = W/1672
cv.setNumThreads(3)
def resize(im):
    return cv.resize(im,(W,H),interpolation=cv.INTER_AREA)
pics=[resize(cv.imread(str(f))) for f in sorted((D/'art').glob('*.png'))]
def ease(a,b,t):
    x=np.clip((t-a)/(b-a),0,1)
    return float(x*x*(3-2*x))
def pulse(t,c,h):
    return (1+math.cos(math.pi*(t-c)/h))/2 if abs(t-c)<h else 0.
def kernel(r):
    return cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*r+1,2*r+1))
def mask(im,points,reach=6):
    p=np.asarray(points,np.float32)*S
    m=np.zeros((H,W),np.uint8)
    cv.fillPoly(m,[p.round().astype('int32')],255)
    if reach:
        zone=np.zeros_like(m)
        zone[cv.dilate(m,kernel(reach))>0]=cv.GC_PR_BGD
        zone[m>0]=cv.GC_PR_FGD
        zone[cv.erode(m,kernel(reach))>0]=cv.GC_FGD
        cv.grabCut(im,zone,None,np.zeros((1,65),float),np.zeros((1,65),float),3,cv.GC_INIT_WITH_MASK)
        m=(zone%2*255).astype('uint8')
    return cv.GaussianBlur(m,(3,3),.65)
def clear(im,m):
    return cv.inpaint(im,cv.dilate((m>12).astype('uint8'),kernel(2)),5,cv.INPAINT_TELEA)
def mix(a,b,m):
    return cv.blendLinear(a,b,1-m,m)
def soft(m):
    return m.astype('float32')/255
class Puppet:
    def __init__(self,im,m):
        self.m=m
        self.rgba=np.dstack((cv.multiply(im,cv.cvtColor(m,cv.COLOR_GRAY2BGR),scale=1/255),m))
    def draw(self,dst,pivot,angle=0,dx=0,dy=0,sx=1,sy=1):
        pos=np.array(pivot)*S
        tr=cv.getRotationMatrix2D(tuple(pos),angle,1.)
        tr[:,:2]=tr[:,:2]@np.diag([sx,sy])
        tr[:,2]=pos+np.array([dx,dy])*S-tr[:,:2]@pos
        spr=cv.warpAffine(self.rgba,tr,(W,H))
        return cv.add(spr[:,:,:3],cv.multiply(dst,cv.cvtColor(255-spr[:,:,3],cv.COLOR_GRAY2BGR),scale=1/255))
def deform(im, fields):
    # Each displacement has compact support. This preserves fixed scenery exactly.
    out=im.copy()
    for cx,cy,rx,ry,dx,dy in fields:
        if abs(dx)+abs(dy)<.001:continue
        x0,x1=max(0,int((cx-rx)*S)),min(W,int((cx+rx)*S)+1)
        y0,y1=max(0,int((cy-ry)*S)),min(H,int((cy+ry)*S)+1)
        x,y=np.meshgrid(np.arange(x0,x1,dtype='float32'),np.arange(y0,y1,dtype='float32'))
        d=((x/S-cx)/rx)**2+((y/S-cy)/ry)**2
        weight=np.maximum(1-d,0)**2
        out[y0:y1,x0:x1]=cv.remap(out,x-dx*S*weight,y-dy*S*weight,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    return out
def camera(im,cx=836,cy=470.5,zoom=1):
    if abs(zoom-1)<1e-7:return im
    tr=np.array([[zoom,0,W/2-zoom*cx*S],[0,zoom,H/2-zoom*cy*H/941]])
    return cv.warpAffine(im,tr,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
def isolate(i,outline,r=6):return Puppet(pics[i],mask(pics[i],outline,r))
egg=isolate(0,EGG); cap=isolate(0,CAP,2)
chick=isolate(1,CHICK,8); cup=isolate(1,CUP,3)
head1=isolate(1,HEAD1,8); head2=isolate(2,HEAD2,8)
def headless(i,head,other,oh):
    clean=clear(pics[i],head.m)
    replace=soft(cv.dilate(head.m,kernel(2)))*(1-soft(cv.dilate(oh.m,kernel(6))))
    return mix(clean,pics[other],replace)
n1=headless(1,head1,2,head2);n2=headless(2,head2,1,head1)
# Alternative exposures of the same workshop provide real grain behind moving parts.
opening=pics[0]; cart=isolate(0,CART0,12)
egg_bg=clear(opening,egg.m)
hatch_mask=mask(opening,[(180,186),(237,124),(300,131),(338,181),(338,628),(221,664),(192,640)],0)
hatch_weight=soft(cv.GaussianBlur(hatch_mask,(15,15),3))
# Reconstruct the interior behind the emerging chick from the unhatched exposure.
# The taller capsule in the unhatched exposure gives a clean source for the empty wall.
yy,xx=np.indices((H,W),dtype='float32')
patch_mask=mask(opening,[(1060,390),(1250,368),(1375,371),(1435,424),(1452,581),(1398,626),(1110,618),(1050,501)],0)
wall=opening.copy()
for row in range(round(421*S),round(596*S)):
    wall[row,round(1114*S):round(1418*S)]=opening[round((419-(row/S-421)*.24)*S),round(1114*S):round(1418*S)]
broad_egg=cv.dilate(egg.m,kernel(10))
wall=mix(opening,wall,soft(cv.GaussianBlur(broad_egg,(9,9),2)))
nestbg=mix(opening,wall,soft(cv.GaussianBlur(patch_mask,(11,11),2)))
chick_clear=soft(cv.GaussianBlur(cv.dilate(chick.m,kernel(13)),(5,5),1))
chick_plate=cup.draw(nestbg,(1270,550))
# Complete the part of the chick that was occluded by the jagged shell rim.
# Use the bird's own cheek down in the approved close-up to texture its breast.
down_alpha=np.clip((1-((xx/S-1198)/51)**2-((yy/S-538)/58)**2)*8,0,1).astype('float32')
down=cv.remap(pics[3],np.float32((1145+(xx/S-1198)*.46)*S),
    np.float32((538+(yy/S-538)*.69)*S),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
rim_x=[1060,1135,1148,1157,1170,1181,1196,1209,1224,1243,1260,1274,1293,1311,1325]
rim_y=[509,519,527,512,538,526,540,537,549,524,536,523,529,506,500]
upper=np.clip((np.interp(xx/S,rim_x,rim_y)-yy/S)*.8,0,1).astype('float32')
visible=soft(chick.m)*upper
full_alpha=visible+(1-visible)*down_alpha
fg=(pics[1]*visible[:,:,None]+down*((1-visible)*down_alpha)[:,:,None])/np.maximum(full_alpha[:,:,None],.0001)
whole_chick=Puppet(np.uint8(np.clip(fg,0,255)),np.uint8(full_alpha*255))
oldlower=Puppet(opening,cv.subtract(egg.m,cap.m))
closeup_region=np.float32(np.clip((1420-xx/S)/125,0,1)*np.clip((836-yy/S)/69,0,1))
def ramp(z):
    z=np.clip(z,0,1)
    return z*z*(3-2*z)
carriage_slide=ramp((xx/S-199)/152)*ramp((1131-xx/S)/112)*ramp((yy/S-8)/68)*ramp((834-yy/S)/39)
jaw=isolate(0,[(480,245),(533,242),(600,240),(598,248),(590,261),(584,266),(556,261),(513,253),(480,248)],1)
jaw_bg=clear(opening,jaw.m)
from articulation import ShellTurn
from closeup import eye
shell_turn=ShellTurn(opening,pics[1],S)
nest_window=np.clip((557-np.indices((H,W),dtype='float32')[0]/S)/3,0,1)
def embrace(t):
    hold=1-ease(10.40,12.65,t)
    settle=pulse(t,12.81,.28)
    breath=pulse(t,13.68,.25)+.65*pulse(t,14.04,.26)
    im=pics[3].copy()
    awake=1-ease(11.58,12.24,t)
    eye(im,pics[1],(1090,512),68,47,awake,S)
    eye(im,pics[1],(986,522),41,31,awake,S)
    quiet=im
    im=deform(im,[(1174,694,477,224,-48*hold,43*hold),
        (1052,647,367,155,-10*hold,12*hold),
        (1080,460,195,158,-8*hold,-10*hold),
        (1040,330,225,190,-12*hold,-15*hold)])
    im=mix(quiet,im,closeup_region)
    im=deform(im,[(1143,676,223,140,0,4*settle),
        (1040,552,65,31,0,9*breath),(1036,531,59,22,0,-4*breath)])
    # Close the eyelid during the embrace, matching the approved painted lid at rest.
    return camera(im,836+16*hold,470.5-12*hold,1+.023*hold)
def intro(t):
    move=1-ease(.17,1.71,t)
    voice=pulse(t,2.01,.23)
    im=opening.copy()
    if voice:
        im=jaw_bg.copy()
        hinge=(599,241)
        p=np.float32([(481,246),(598,240),(573,245+11*voice),(493,246+22*voice)])*S
        cv.fillPoly(im,[p.round().astype('int32')],(12,23,45),cv.LINE_AA)
        im=jaw.draw(im,hinge,angle=12*voice)
    if move:
        im=cv.remap(im,xx-31*S*move*carriage_slide,yy,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    h=ease(.02,1.16,t)
    # Only the narrow door area is replaced as the light enters.
    im=mix(im,pics[1],hatch_weight*h*(1-soft(cart.m)))
    tap=pulse(t,2.41,.11)-.83*pulse(t,2.56,.10)+1.35*pulse(t,2.72,.12)
    if abs(tap)>.001:
        im=mix(im,egg_bg,soft(cv.dilate(egg.m,kernel(4))))
        im=egg.draw(im,(1270,595),angle=4.8*tap)
    voice=pulse(t,1.98,.23)
    im=deform(im,[(509,244,98,28,0,-9*voice),(610,178,134,108,-4*voice,-9*voice)])
    return camera(im,836-66*move,470.5-23*move,1+.13*move)
def hatching(t):
    a=ease(3.18,4.13,t); pop=ease(3.28,4.21,t)
    mid=pulse(t,3.91,.33); rim=ease(3.20,3.38,t)
    emerging=chick.draw(nestbg,(1200,540),angle=-6*mid,dy=163*(1-pop)-9*mid,sx=.50+.50*pop)
    im=mix(nestbg,emerging,nest_window)
    # The opaque front rim occludes the emerging body.
    lower=oldlower.draw(im,(1270,550)); new=cup.draw(im,(1270,550))
    im=mix(lower,new,np.full((H,W),rim,np.float32))
    # The upper shell pivots up and to the right, then reveals its photographed interior.
    im=shell_turn.draw(im,a)
    return camera(im,1202,492,1.92+.09*ease(2.93,4.45,t))
def medium(t):
    # Both directional poses have a real joint. A cut to the hatch covers the reversal.
    if 7.85<=t<8.25:
        im=head2.draw(n2,(753,289),angle=-11*(1-ease(7.85,8.25,t)))
        return camera(im,389,344,2.28+.04*ease(7.85,8.25,t))
    if 8.25<=t<9.62:
        turn=ease(9.14,9.62,t)
        im=head2.draw(n2,(753,289),angle=-17*turn+1.8*pulse(t,8.80,.16))
    else:
        brake=1-ease(4.58,5.4166667,t)
        look=ease(7.25,7.85,t)
        if t>=9.62:look=0
        ret=(1-ease(9.62,10.12,t)) if t>=9.62 else 0
        if t>=7:brake=0
        angle=14*brake+21*look+17*ret
        im=head1.draw(n1,(765,318),angle=angle,dy=-3*brake) if angle else pics[1].copy()
        if brake:
            im=cv.remap(im,xx-32*S*brake*carriage_slide,yy,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
        im=deform(im,[(800,599,125,95,0,-15*brake),(758,673,117,75,0,-7*brake)])
    # Two syllables and a reaching gesture synced to the original chick voice.
    reach=pulse(t,6.88,.59); syll=pulse(t,6.73,.115)+pulse(t,6.98,.13)
    im=deform(im,[(1094,465,103,96,-9*reach,-19*reach),(1283,474,81,84,7*reach,-13*reach),
          (1196,448,90,86,0,-6*reach),(1159,434,40,34,-3*syll,-6*syll),
          (1162,450,32,23,0,7*syll)])
    # Only the two approved medium anchors use their unaltered source frame.
    if abs(t-130/24)<.0001:return pics[1]
    if abs(t-198/24)<.0001:return pics[2]
    if 9.62<=t<10.42:
        hop=ease(9.67,10.40,t)
        if hop:
            im=mix(im,chick_plate,chick_clear)
            im=whole_chick.draw(im,(1199,550),angle=8*hop,dx=-46*hop,dy=10*hop-9*math.sin(hop*math.pi))
            im=cup.draw(im,(1270,550))
        return camera(im,1094-8*hop,348+2*hop,2.92+.08*hop)
    return im
def frame(f):
    t=f/24
    if t<2.96:return intro(t)
    if t<4.58:return hatching(t)
    if t<10.42:return medium(t)
    return embrace(t)
def render():
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'picture.mp4')]
    pipe=subprocess.Popen(args,stdin=subprocess.PIPE)
    for f in range(360):pipe.stdin.write(frame(f).tobytes())
    pipe.stdin.close()
    if pipe.wait():raise RuntimeError('ffmpeg video encode failed')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(D/'picture.mp4'),'-i',str(D/'audio/mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(D/'The-Borrowed-Minute.mp4')],check=True)
if __name__=='__main__':
    if '--proof' in sys.argv:
        imgs=[cv.resize(frame(f),(384,216)) for f in (0,48,68,72,80,89,95,106,116,130,165,185,189,198,228,232,252,262,290,350)]
        cv.imwrite(str(D/'workprint.jpg'),np.vstack([np.hstack(imgs[i:i+4]) for i in range(0,len(imgs),4)]))
    else:render()

