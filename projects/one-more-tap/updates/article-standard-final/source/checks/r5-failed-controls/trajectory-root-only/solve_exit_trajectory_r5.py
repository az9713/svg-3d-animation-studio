"""Whole-interval constrained pelvis solve. Fixed authored sole contacts and fixed .54m leg bones.
No renderer or new service: the original Blender builder reads the resulting local motion data.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
D=Path(__file__).resolve().parents[1];source=D/'motion/exit-input-r5.json';data=json.loads(source.read_text());samples=data['samples'];N=len(samples);ref=np.array([x['root'] for x in samples]);hips=np.array([[y['hip_local'] for y in x['feet']] for x in samples]);feet=np.array([[y['position'] for y in x['feet']] for x in samples]);yaw=np.array([[y['yaw'] for y in x['feet']] for x in samples]);theta=np.array([x['root_yaw'] for x in samples]);C=np.cos(theta);S=np.sin(theta);offset=hips.copy();offset[:,:,0]=C[:,None]*hips[:,:,0]-S[:,None]*hips[:,:,1];offset[:,:,1]=S[:,None]*hips[:,:,0]+C[:,None]*hips[:,:,1]
toe=np.stack((np.sin(yaw),-np.cos(yaw),np.zeros_like(yaw)),axis=-1);right=np.stack((np.cos(yaw),np.sin(yaw),np.zeros_like(yaw)),axis=-1);L=.54

def evaluate(x):
 roots=x.reshape(N,3);hip=roots[:,None,:]+offset;delta=feet-hip;length=np.linalg.norm(delta,axis=2);axis=delta/np.maximum(length[:,:,None],1e-9);p=toe-axis*np.sum(toe*axis,axis=2)[:,:,None];p/=np.maximum(np.linalg.norm(p,axis=2)[:,:,None],1e-9);height=np.sqrt(np.maximum(1e-10,L*L-(length/2)**2));knees=(hip+feet)/2+p*height[:,:,None];tibia=knees-feet;forward=np.sum(tibia*toe,axis=2);lateral=np.sum(tibia*right,axis=2);up=tibia[:,:,2];return roots,length,knees,forward,lateral,up

def constraints(x):
 r,length,knee,f,l,u=evaluate(x)
 return np.concatenate([(1.079-length).ravel(),(length-.24).ravel(),(u-.02).ravel(),(u-f).ravel(),(u*np.tan(np.deg2rad(55))+f).ravel(),(u*np.tan(np.deg2rad(30))-l).ravel(),(u*np.tan(np.deg2rad(30))+l).ravel()])

def objective(x):
 roots=x.reshape(N,3);deviation=np.sum(((roots-ref)/np.array([.25,.25,.25]))**2);smooth=np.sum(np.diff(roots,n=2,axis=0)**2)*300;velocity=np.sum(np.diff(roots,axis=0)**2)*2;return (deviation+smooth+velocity)/N

count=0;started=time.time()
def progress(x):
 global count
 count+=1
 if count%10==0:print('EXIT_SOLVE',count,'minimum_constraint',float(constraints(x).min()),'objective',objective(x),'elapsed',round(time.time()-started,1),flush=True)
# Endpoints bind the unchanged neighboring native motion; interior roots are solved together.
def endpoints(x):return np.r_[x[:3]-ref[0],x[-3:]-ref[-1]]
bounds=[]
for i in range(N):bounds.extend([(.35,1.85),(.15,1.20),(ref[i,2]-.45,ref[i,2]+.45)])
result=minimize(objective,ref.ravel(),method='SLSQP',bounds=bounds,constraints=[{'type':'ineq','fun':constraints},{'type':'eq','fun':endpoints}],options={'maxiter':250,'ftol':1e-10,'disp':True},callback=progress)
roots,length,knees,forward,lateral,up=evaluate(result.x);dorsi=np.rad2deg(np.arctan2(forward,up));inversion=np.rad2deg(np.arctan2(lateral,up));violations=[]
for i,sample in enumerate(samples):
 for j,foot in enumerate(sample['feet']):
  if abs(inversion[i,j])>30.0001 or dorsi[i,j]>45.0001 or dorsi[i,j]<-55.0001 or length[i,j]>1.079001 or length[i,j]<.239999:violations.append({'frame':sample['frame'],'raw_side':foot['raw_side'],'anatomical_side':foot['anatomical_side'],'hip_ankle_distance_m':float(length[i,j]),'ankle_dorsiflexion_deg':float(dorsi[i,j]),'ankle_inversion_deg':float(inversion[i,j])})
rows=[]
for i,sample in enumerate(samples):rows.append({'frame':sample['frame'],'root':roots[i].tolist(),'root_yaw':sample['root_yaw'],'feet':sample['feet']})
report={'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_native_sha256':data['source_native_sha256'],'solver':'local SciPy SLSQP, all 109 half-frame roots solved together','success':bool(result.success),'message':str(result.message),'minimum_constraint':float(constraints(result.x).min()),'objective':float(result.fun),'iterations':result.nit,'elapsed_s':time.time()-started,'fixed_leg_lengths_m':[L,L],'fixed_sole_world_positions':True,'fixed_sole_yaws':True,'continuity_terms':'second differences weight300 and first differences weight2; original motion deviation; exact endpoint continuity','thresholds':{'dorsiflexion_max_deg':45,'plantarflexion_max_deg':55,'inversion_absolute_max_deg':30,'maximum_hip_ankle_reach_m':1.079,'minimum_hip_ankle_distance_m':.24},'violations':violations,'passed':not violations and constraints(result.x).min()>-1e-6,'samples':rows}
(D/'checks/exit-trajectory-solve-r5.json').write_text(json.dumps(report,indent=2));(D/'motion/exit-solved-r5.json').write_text(json.dumps(report,indent=2));print('EXIT_SOLVE_RESULT',report['passed'],len(violations),report['minimum_constraint'],flush=True)
