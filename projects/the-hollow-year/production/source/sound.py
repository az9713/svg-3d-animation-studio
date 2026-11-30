"""Original synchronized field-study score. All sounds synthesized offline."""
from pathlib import Path
import numpy as np
from scipy.signal import sosfilt,butter
from scipy.io.wavfile import write
p=Path(__file__).resolve().parent.parent
sr=48000;n=16*sr;t=np.arange(n)/sr
rng=np.random.default_rng(248)
mix=np.zeros((n,2))
def put(start,x,pan=0):
    a=round(start*sr);b=min(n,a+len(x))
    if b<=a:return
    mix[a:b]+=x[:b-a,None]*np.sqrt([(1-pan)*.5,(1+pan)*.5])
def env(a,b,width):
    return np.clip((t-a)/width,0,1)*np.clip((b-t)/width,0,1)
def field(low,high):
    v=sosfilt(butter(3,[low,high],fs=sr,btype='band',output='sos'),rng.normal(size=n))
    return v/(v.std()+1e-6)
for channel in range(2):
    mix[:,channel]+=.019*field(130,760)*(.7+.3*np.sin(1.4*t+channel*.4))*env(-.01,16,.5)
    mix[:,channel]+=.052*field(650,7800)*env(3.77,8.30,.44)*(.95+.05*np.sin(8*t))
    mix[:,channel]+=.020*field(1200,3700)*env(7.92,12.46,.7)*(.66+.34*np.sin(5*t+.5*np.sin(t*7)))
def chirp(at,fr,to,dur,volume,pan):
    u=np.arange(round(sr*dur))/sr
    hz=fr+(to-fr)*u/dur+43*np.sin(u*58)
    ph=np.cumsum(hz)*2*np.pi/sr
    e=np.sin(np.pi*u/dur)**1.65
    put(at,volume*e*(np.sin(ph)+.10*np.sin(ph*2)),pan)
for at,fr,to,dur in [(1.13,2950,3800,.14),(1.33,3900,2660,.20),(2.65,3210,4060,.12),(2.83,3990,3300,.13),(8.36,2580,3310,.19),(8.58,3720,3140,.22),(8.85,2850,3420,.18),(9.06,3300,2580,.23)]:
    chirp(at,fr,to,dur,.078 if at<4 else .13,-.32 if at>8 else .45)
for i in range(190):
    at=rng.uniform(4.02,7.98);dur=.10;u=np.arange(int(sr*dur))/sr;fr=rng.uniform(490,2100)
    pulse=np.sin(2*np.pi*(fr*u+fr*.022*(1-np.exp(-u/.014))))*np.exp(-u/.014)
    put(at,rng.uniform(.013,.06)*pulse,rng.uniform(-.85,.85))
# A sparse four-note motif; winter returns the first tone one octave higher.
for at,fr,dur,amp in [(0,293.665,3.2,.105),(.78,440,2.5,.047),(3.92,349.228,3.45,.068),(7.99,261.626,3.4,.097),(9.15,392,2,.044),(12,293.665,3.6,.092),(14.76,587.33,1.2,.060)]:
    u=np.arange(int(sr*dur))/sr
    tone=sum((np.sin(2*np.pi*fr*k*u)*np.exp(-u/(1.21/k)))/k**1.65 for k in (1,2.01,3.98))
    put(at,amp*tone*(1-np.exp(-u/.035))*np.minimum(1,(dur-u)/.16),-.18)
# Four soft wingbeats, panning with the bird as it leaves the perch.
for j in range(4):
    u=np.arange(int(.14*sr))/sr
    noise=rng.normal(size=len(u))
    feather=sosfilt(butter(2,[380,2400],btype='bandpass',fs=sr,output='sos'),noise)
    put(9.00+j*6.9/24,feather*np.sin(np.pi*u/.14)**2*(.089-.012*j),-.13-.16*j)
mix*=np.minimum(1,np.minimum(t/.11,(16-t)/.42))[:,None]
mix=np.tanh(mix*2.0)
write(str(p/'Woodland soundscape.wav'),sr,(mix*32767).astype('<i2'))
