"""JO exit leg-feasibility experiment, not a film/skin/contact approval.
Fixed .54m bones; invariant stance anchors; solve all roots and unplanted feet together.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import atexit,hashlib,json,sys,time,traceback
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
D=Path(__file__).resolve().parents[1];LIVE=D/'checks/r5-solver-live';LIVE.mkdir(exist_ok=True)
SOURCE_HASH=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();INPUT=D/'motion/exit-input-r5.json';INPUT_HASH=hashlib.sha256(INPUT.read_bytes()).hexdigest();data=json.loads(INPUT.read_text());samples=data['samples'];N=len(samples);frames=np.array([s['frame'] for s in samples]);started=time.time();state={'schema':'JO-exit-leg-feasibility-r5-v3','pid':os.getpid(),'source_sha256':SOURCE_HASH,'input_sha256':INPUT_HASH,'source_native_sha256':data['source_native_sha256'],'started_utc':datetime.now(timezone.utc).isoformat(),'stage':'starting','terminal':False,'matrix_columns':['root_x','root_y','root_z','RIGHT_foot_x','RIGHT_foot_y','RIGHT_foot_z','LEFT_foot_x','LEFT_foot_y','LEFT_foot_z','RIGHT_foot_yaw','LEFT_foot_yaw'],'matrix_shape':[N,11],'frame_range':[float(frames[0]),float(frames[-1])],'sample_interval_frames':.5,'threads':1}

def atomic_json(path,value):
 temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(json.dumps(value,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x)));os.replace(temp,path)
def status(**kwargs):state.update(kwargs);atomic_json(LIVE/'run-status.json',state)
def unfinished():
 if not state['terminal']:status(stage='failed_without_result',terminal=True,reason='Process exited without a solver result; inspect solver.log')
atexit.register(unfinished);status();print('SOLVER_START',json.dumps(state),flush=True)
ref=np.zeros((N,11));hips=np.array([[p['hip_local'] for p in s['feet']] for s in samples]);theta=np.array([s['root_yaw'] for s in samples]);planted=np.array([[p['support'] is not None for p in s['feet']] for s in samples]);C=np.cos(theta);S=np.sin(theta);offset=hips.copy();offset[:,:,0]=C[:,None]*hips[:,:,0]-S[:,None]*hips[:,:,1];offset[:,:,1]=S[:,None]*hips[:,:,0]+C[:,None]*hips[:,:,1]
for i,s in enumerate(samples):ref[i,:3]=s['root'];ref[i,3:9]=np.array([p['position'] for p in s['feet']]).ravel();ref[i,9:]=[p['yaw'] for p in s['feet']]
ref[:,9:]=np.unwrap(ref[:,9:],axis=0);original_ref=ref.copy();anchors=[]
# A stance means one invariant pose, not a sequence of sliding per-frame source positions.
for j in range(2):
 i=0
 while i<N:
  label=samples[i]['feet'][j]['support']
  if label is None:i+=1;continue
  end=i+1
  while end<N and samples[end]['feet'][j]['support']==label:end+=1
  p=ref[i,3+3*j:6+3*j].copy();yaw=ref[i,9+j]
  maximum=float(np.max(np.linalg.norm(ref[i:end,3+3*j:6+3*j]-p,axis=1)))
  ref[i:end,3+3*j:6+3*j]=p;ref[i:end,9+j]=yaw
  anchors.append({'raw_side':-1 if j==0 else 1,'anatomical_side':'RIGHT' if j==0 else 'LEFT','support':label,'frames':[float(frames[i]),float(frames[end-1])],'position':p.tolist(),'yaw':float(yaw),'removed_authored_stance_slide_max_m':maximum});i=end
atomic_json(LIVE/'planned-contact-anchors.json',anchors)
dt=1/48;L=.54;clearance=np.zeros((N,2))
for j in range(2):
 contacts=frames[planted[:,j]]
 for i,f in enumerate(frames):clearance[i,j]=.1+.12*min(1,float(np.min(abs(contacts-f)))/2)

def evaluate(X):
 roots=X[:,:3];feet=X[:,3:9].reshape(-1,2,3);yaw=X[:,9:];toe=np.stack((np.sin(yaw),-np.cos(yaw),np.zeros_like(yaw)),axis=-1);right=np.stack((np.cos(yaw),np.sin(yaw),np.zeros_like(yaw)),axis=-1);hip=roots[:,None,:]+offset;delta=feet-hip;length=np.linalg.norm(delta,axis=2);axis=delta/np.maximum(length[:,:,None],1e-9);pole=toe-axis*np.sum(toe*axis,axis=2)[:,:,None];pole/=np.maximum(np.linalg.norm(pole,axis=2)[:,:,None],1e-9);height=np.sqrt(np.maximum(1e-10,L*L-(length/2)**2));knees=(hip+feet)/2+pole*height[:,:,None];tibia=knees-feet;forward=np.sum(tibia*toe,axis=2);lateral=np.sum(tibia*right,axis=2);up=tibia[:,:,2];return roots,feet,yaw,length,knees,forward,lateral,up

def local_constraints(X,physical=False):
 r,p,y,d,k,f,l,u=evaluate(X);reach,dmin,kneeup,df,pf,inv=(1.079,.24,.02,45,55,30) if physical else (1.075,.245,.03,44,54,29)
 geometric=np.stack((reach-d,d-dmin,u-kneeup,u*np.tan(np.deg2rad(df))-f,u*np.tan(np.deg2rad(pf))+f,u*np.tan(np.deg2rad(inv))-l,u*np.tan(np.deg2rad(inv))+l),axis=-1)
 floor=p[:,:,2]-(clearance+(0 if physical else .004)-4*np.maximum(p[:,:,0]-.92,0));floor=np.where(planted,1,floor)
 return np.concatenate((geometric.reshape(N,-1),floor),axis=1)

def all_constraints(x,physical=False):
 X=x.reshape(N,11);r,p,y,*_=evaluate(X);speed,yaw_speed=(5,12) if physical else (4.8,11.5)
 return np.r_[local_constraints(X,physical).ravel(),(speed*dt-np.linalg.norm(np.diff(p,axis=0),axis=2)).ravel(),(speed*dt-np.linalg.norm(np.diff(r,axis=0),axis=1)).ravel(),(yaw_speed*dt-np.abs(np.diff(y,axis=0))).ravel()]

def checkpoint(x,stage,iteration):
 temp=LIVE/'checkpoint.npy.tmp'
 with temp.open('wb') as stream:np.save(stream,np.asarray(x,dtype=np.float64).reshape(N,11))
 os.replace(temp,LIVE/'checkpoint.npy');status(stage=stage,iteration=int(iteration),elapsed_s=time.time()-started,minimum_internal_constraint=float(all_constraints(x).min()),minimum_physical_constraint=float(all_constraints(x,True).min()),checkpoint='checks/r5-solver-live/checkpoint.npy');atomic_json(LIVE/'checkpoint.json',state)
scale=np.array([.25,.25,.25,.30,.30,.30,.30,.30,.30,.8,.8]);bounds=[]
for i in range(N):
 row=[(.35,1.85),(.15,1.20),(ref[i,2]-.45,ref[i,2]+.45)]
 for j in range(2):
  p=ref[i,3+3*j:6+3*j];row.extend([(p[0],p[0]),(p[1],p[1]),(p[2],p[2])] if planted[i,j] else [(max(.2,p[0]-.40),min(1.95,p[0]+.4)),(.05,1.15),(p[2]-.05,p[2]+.65)])
 for j in range(2):row.append((ref[i,9+j],ref[i,9+j]) if planted[i,j] else (ref[i,9+j]-1.7,ref[i,9+j]+1.7))
 if i in [0,N-1]:row=[(float(v),float(v)) for v in ref[i]]
 bounds.append(row)
lower=np.array([[a for a,b in row] for row in bounds]);upper=np.array([[b for a,b in row] for row in bounds]);warm=np.clip(ref,lower,upper)
if '--resume' in sys.argv:
 saved=json.loads((LIVE/'checkpoint.json').read_text());assert saved['input_sha256']==INPUT_HASH and saved['source_sha256']==SOURCE_HASH,'Checkpoint/input/source mismatch';warm=np.load(LIVE/'checkpoint.npy');assert warm.shape==(N,11);print('RESUMED_CHECKPOINT',saved['iteration'],flush=True)
else:
 checkpoint(warm.ravel(),'local_warm_start',0)
 for i in range(1,N-1):
  def c_local(v):X=warm.copy();X[i]=v;return local_constraints(X)[i]
  def obj_local(v):return float(np.sum(((v-ref[i])/scale)**2))
  fit=minimize(obj_local,warm[i],method='SLSQP',bounds=bounds[i],constraints=[{'type':'ineq','fun':c_local}],options={'maxiter':120,'ftol':1e-10});warm[i]=fit.x
  if i%12==0:print('EXIT_WARM',frames[i],float(c_local(fit.x).min()),flush=True);checkpoint(warm.ravel(),'local_warm_start',i)

def objective(x):
 X=x.reshape(N,11);deviation=np.sum(((X-ref)/scale)**2);smooth=np.sum((np.diff(X,n=2,axis=0)/scale)**2)*30;velocity=np.sum((np.diff(X,axis=0)/scale)**2)*.5;return (deviation+smooth+velocity)/N
count=0

def progress(x):
 global count
 count+=1
 if count%5==0:checkpoint(x,'coupled_solve',count);print('EXIT_COUPLED',count,state['minimum_internal_constraint'],state['minimum_physical_constraint'],objective(x),round(time.time()-started,1),flush=True)
try:
 result=minimize(objective,warm.ravel(),method='SLSQP',bounds=[v for row in bounds for v in row],constraints=[{'type':'ineq','fun':all_constraints}],options={'maxiter':400,'ftol':1e-9,'disp':True},callback=progress);checkpoint(result.x,'terminal_validation',result.nit)
 X=result.x.reshape(N,11);r,p,y,length,k,f,l,u=evaluate(X);dorsi=np.rad2deg(np.arctan2(f,u));inversion=np.rad2deg(np.arctan2(l,u));violations=[]
 for i,s in enumerate(samples):
  for j,foot in enumerate(s['feet']):
   if abs(inversion[i,j])>30 or dorsi[i,j]>45 or dorsi[i,j]<-55 or length[i,j]>1.079 or length[i,j]<.24:violations.append({'frame':s['frame'],'raw_side':foot['raw_side'],'anatomical_side':foot['anatomical_side'],'hip_ankle_distance_m':float(length[i,j]),'dorsiflexion_deg':float(dorsi[i,j]),'inversion_deg':float(inversion[i,j])})
 rows=[]
 for i,s in enumerate(samples):
  feet=[dict(foot,position=p[i,j].tolist(),yaw=float(y[i,j])) for j,foot in enumerate(s['feet'])];rows.append({'frame':s['frame'],'root':r[i].tolist(),'root_yaw':s['root_yaw'],'feet':feet})
 minimum=float(all_constraints(result.x,True).min());foot_speed=float(np.max(np.linalg.norm(np.diff(p,axis=0),axis=2))/dt);root_speed=float(np.max(np.linalg.norm(np.diff(r,axis=0),axis=1))/dt);yaw_speed=float(np.max(np.abs(np.diff(y,axis=0)))/dt)
 report={'schema':state['schema'],'pid':os.getpid(),'solver_source_sha256':SOURCE_HASH,'input_sha256':INPUT_HASH,'source_native_sha256':data['source_native_sha256'],'solver':'SLSQP with per-frame warm starts and one coupled 109-half-frame optimization','optimizer_success':bool(result.success),'optimizer_message':str(result.message),'minimum_internal_constraint':float(all_constraints(result.x).min()),'minimum_physical_constraint':minimum,'iterations':int(result.nit),'elapsed_s':time.time()-started,'fixed_leg_lengths_m':[L,L],'invariant_planted_contact_anchors':anchors,'unplanted_foot_positions_and_yaws_solved':True,'hard_acceptance_bounds':{'dorsiflexion_max_deg':45,'plantarflexion_max_deg':55,'inversion_abs_max_deg':30,'hip_ankle_reach_m':[.24,1.079],'foot_and_root_speed_max_m_s':5,'foot_yaw_speed_max_rad_s':12},'stricter_optimization_targets':'44/54/29 degree ankle cones; 1.075m reach; 4.8m/s translation; 11.5rad/s yaw; +4mm provisional deck clearance','maximum_foot_speed_m_s':foot_speed,'maximum_root_speed_m_s':root_speed,'maximum_foot_yaw_speed_rad_s':yaw_speed,'violations':violations,'passed_leg_feasibility':bool(not violations and minimum>=0 and foot_speed<=5 and root_speed<=5 and yaw_speed<=12),'scope':'Planned leg feasibility only. NOT ADOPTED. No native segment, arm reach, actual surface/contact, grasp, body/garment self-contact, full continuity, artistic or full-film acceptance. Provisional deck envelope is not an actual mesh support test.','tail_contact_hold_required_after_frame':float(frames[-1]),'samples':rows}
 atomic_json(LIVE/'result.json',report);atomic_json(D/'checks/exit-trajectory-solve-r5.json',report);atomic_json(D/'motion/exit-solved-r5.json',report);status(stage='completed',terminal=True,passed_leg_feasibility=report['passed_leg_feasibility'],result='checks/r5-solver-live/result.json');print('EXIT_SOLVE_RESULT',report['passed_leg_feasibility'],len(violations),minimum,flush=True)
except Exception as error:
 status(stage='failed',terminal=True,error_type=type(error).__name__,error=str(error));traceback.print_exc();raise
