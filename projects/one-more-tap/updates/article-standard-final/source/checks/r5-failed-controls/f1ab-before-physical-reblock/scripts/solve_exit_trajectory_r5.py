"""Leg feasibility experiment: optimize the complete exit, never stretch a leg or move a planted sole."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
D=Path(__file__).resolve().parents[1];source=D/'motion/exit-input-r5.json';data=json.loads(source.read_text());samples=data['samples'];N=len(samples);frames=np.array([x['frame'] for x in samples]);ref=np.zeros((N,11));hips=np.array([[p['hip_local'] for p in x['feet']] for x in samples]);theta=np.array([x['root_yaw'] for x in samples]);planted=np.array([[p['support'] is not None for p in x['feet']] for x in samples]);C=np.cos(theta);S=np.sin(theta);offset=hips.copy();offset[:,:,0]=C[:,None]*hips[:,:,0]-S[:,None]*hips[:,:,1];offset[:,:,1]=S[:,None]*hips[:,:,0]+C[:,None]*hips[:,:,1]
for i,s in enumerate(samples):ref[i,:3]=s['root'];ref[i,3:9]=np.array([p['position'] for p in s['feet']]).ravel();ref[i,9:]=[p['yaw'] for p in s['feet']]
ref[:,9:]=np.unwrap(ref[:,9:],axis=0);dt=1/48;L=.54;clearance=np.zeros((N,2))
for j in range(2):
 contacts=frames[planted[:,j]]
 for i,f in enumerate(frames):clearance[i,j]=.1+.12*min(1,float(np.min(abs(contacts-f)))/2)

def evaluate(X):
 roots=X[:,:3];feet=X[:,3:9].reshape(-1,2,3);yaw=X[:,9:];toe=np.stack((np.sin(yaw),-np.cos(yaw),np.zeros_like(yaw)),axis=-1);right=np.stack((np.cos(yaw),np.sin(yaw),np.zeros_like(yaw)),axis=-1);hip=roots[:,None,:]+offset;delta=feet-hip;length=np.linalg.norm(delta,axis=2);axis=delta/np.maximum(length[:,:,None],1e-9);pole=toe-axis*np.sum(toe*axis,axis=2)[:,:,None];pole/=np.maximum(np.linalg.norm(pole,axis=2)[:,:,None],1e-9);height=np.sqrt(np.maximum(1e-10,L*L-(length/2)**2));knees=(hip+feet)/2+pole*height[:,:,None];tibia=knees-feet;forward=np.sum(tibia*toe,axis=2);lateral=np.sum(tibia*right,axis=2);up=tibia[:,:,2];return roots,feet,yaw,length,knees,forward,lateral,up

def local_constraints(X):
 r,p,y,d,k,f,l,u=evaluate(X);geometric=np.stack((1.079-d,d-.24,u-.02,u-f,u*np.tan(np.deg2rad(55))+f,u*np.tan(np.deg2rad(30))-l,u*np.tan(np.deg2rad(30))+l),axis=-1)
 floor=p[:,:,2]-(clearance-4*np.maximum(p[:,:,0]-.92,0));floor=np.where(planted,1,floor)
 return np.concatenate((geometric.reshape(N,-1),floor),axis=1)

def all_constraints(x):
 X=x.reshape(N,11);r,p,y,*_=evaluate(X);return np.r_[local_constraints(X).ravel(),(5*dt-np.linalg.norm(np.diff(p,axis=0),axis=2)).ravel(),(5*dt-np.linalg.norm(np.diff(r,axis=0),axis=1)).ravel(),(12*dt-np.abs(np.diff(y,axis=0))).ravel()]

scale=np.array([.25,.25,.25,.30,.30,.30,.30,.30,.30,.8,.8]);bounds=[]
for i in range(N):
 row=[(.35,1.85),(.15,1.20),(ref[i,2]-.45,ref[i,2]+.45)]
 for j in range(2):
  p=ref[i,3+3*j:6+3*j]
  row.extend([(p[0],p[0]),(p[1],p[1]),(p[2],p[2])] if planted[i,j] else [(max(.2,p[0]-.40),min(1.95,p[0]+.4)),(.05,1.15),(p[2]-.05,p[2]+.65)])
 for j in range(2):row.append((ref[i,9+j],ref[i,9+j]) if planted[i,j] else (ref[i,9+j]-1.7,ref[i,9+j]+1.7))
 if i in [0,N-1]:row=[(float(v),float(v)) for v in ref[i]]
 bounds.append(row)
lower=np.array([[a for a,b in row] for row in bounds]);upper=np.array([[b for a,b in row] for row in bounds]);warm=np.clip(ref,lower,upper)
# Feasible local initial guesses seed the subsequent coupled whole-interval solve.
for i in range(1,N-1):
 def c_local(v):
  X=warm.copy();X[i]=v;return local_constraints(X)[i]
 def obj_local(v):return float(np.sum(((v-ref[i])/scale)**2))
 result=minimize(obj_local,warm[i],method='SLSQP',bounds=bounds[i],constraints=[{'type':'ineq','fun':c_local}],options={'maxiter':120,'ftol':1e-10})
 warm[i]=result.x
 if i%12==0:print('EXIT_WARM',frames[i],float(c_local(result.x).min()),flush=True)

def objective(x):
 X=x.reshape(N,11);deviation=np.sum(((X-ref)/scale)**2);smooth=np.sum((np.diff(X,n=2,axis=0)/scale)**2)*30;velocity=np.sum((np.diff(X,axis=0)/scale)**2)*.5;return (deviation+smooth+velocity)/N
started=time.time();count=0

def progress(x):
 global count
 count+=1
 if count%5==0:print('EXIT_COUPLED',count,float(all_constraints(x).min()),objective(x),round(time.time()-started,1),flush=True)
result=minimize(objective,warm.ravel(),method='SLSQP',bounds=[x for row in bounds for x in row],constraints=[{'type':'ineq','fun':all_constraints}],options={'maxiter':200,'ftol':1e-9,'disp':True},callback=progress)
np.save(D/'motion/exit-solver-state-r5.npy',result.x)
X=result.x.reshape(N,11);r,p,y,length,k,f,l,u=evaluate(X);dorsi=np.rad2deg(np.arctan2(f,u));inversion=np.rad2deg(np.arctan2(l,u));violations=[]
for i,sample in enumerate(samples):
 for j,foot in enumerate(sample['feet']):
  if abs(inversion[i,j])>30.0001 or dorsi[i,j]>45.0001 or dorsi[i,j]<-55.0001 or length[i,j]>1.079001 or length[i,j]<.239999:violations.append({'frame':sample['frame'],'raw_side':foot['raw_side'],'anatomical_side':foot['anatomical_side'],'hip_ankle_distance_m':float(length[i,j]),'dorsiflexion_deg':float(dorsi[i,j]),'inversion_deg':float(inversion[i,j])})
rows=[]
for i,sample in enumerate(samples):
 feet=[]
 for j,foot in enumerate(sample['feet']):feet.append(dict(foot,position=p[i,j].tolist(),yaw=float(y[i,j])))
 rows.append({'frame':sample['frame'],'root':r[i].tolist(),'root_yaw':sample['root_yaw'],'feet':feet})
report={'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_native_sha256':data['source_native_sha256'],'solver':'Local SciPy SLSQP with feasible per-frame warm starts, followed by one coupled 109-half-frame constrained optimization','success':bool(result.success),'message':str(result.message),'minimum_constraint':float(all_constraints(result.x).min()),'iterations':result.nit,'elapsed_s':time.time()-started,'fixed_leg_lengths_m':[L,L],'all_planted_sole_positions_and_yaws_fixed':True,'unplanted_foot_positions_and_yaws_solved':True,'bounds':{'dorsiflexion_max_deg':45,'plantarflexion_max_deg':55,'inversion_abs_max_deg':30,'reach_m':[.24,1.079],'foot_and_root_speed_max_m_s':5,'foot_yaw_speed_max_rad_s':12},'maximum_foot_speed_m_s':float(np.max(np.linalg.norm(np.diff(p,axis=0),axis=2))/dt),'maximum_root_speed_m_s':float(np.max(np.linalg.norm(np.diff(r,axis=0),axis=1))/dt),'violations':violations,'passed':bool(not violations and all_constraints(result.x).min()>-1e-6),'scope':'Leg feasibility candidate only. Not adopted until actual native segment lengths, body surfaces, hand support/reach, rails, garments and full contact gates are verified.','samples':rows}
(D/'checks/exit-trajectory-solve-r5.json').write_text(json.dumps(report,indent=2));(D/'motion/exit-solved-r5.json').write_text(json.dumps(report,indent=2));print('EXIT_SOLVE_RESULT',report['passed'],len(violations),report['minimum_constraint'],flush=True)
