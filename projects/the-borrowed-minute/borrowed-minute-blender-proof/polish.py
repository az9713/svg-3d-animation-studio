"""Round the chick's occluded jaw and sample its own plumage for new surfaces."""
from pathlib import Path
import numpy as np,cv2 as cv
from skimage.measure import marching_cubes
D=Path(__file__).resolve().parent;A=D/'assets'
h,w=706,1254;y,x=np.indices((h,w),dtype='float32')
im=cv.imread(str(A/'approved-embrace.jpg'))
# A continuous curved lower jaw can now turn away from the original shoulder occlusion.
for filename in ['awake.jpg','chick-face.jpg']:
 face=cv.imread(str(A/filename))
 invalid=np.clip((y-400-.39*(x-717))/8,0,1)
 sample=cv.remap(im,(846+(x-801)*.48).astype('float32'),(414+(y-423)*.36).astype('float32'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 face=cv.blendLinear(face,sample,1-invalid,invalid)
 cv.imwrite(str(A/filename),face,[cv.IMWRITE_JPEG_QUALITY,99])
x0,y0=711,309;step=2;xs=np.arange(x0,919,step);ys=np.arange(y0,469,step)
X,Y=np.meshgrid(xs,ys)
rad=np.sqrt(((X-810)/90)**2+((Y-387)/68)**2)
theta=np.arctan2((Y-387)/68,(X-810)/90)
edge=1+.009*np.sin(23*theta)+.005*np.sin(44*theta)
half=60*np.sqrt(np.maximum(0,1-(rad/edge)**2))
ds=np.arange(-66,68,step)
field=np.minimum((edge-rad)[:,:,None]*65,half[:,:,None]-abs(ds)[None,None,:])
vs,fs,_,_=marching_cubes(field.astype('float32'),0)
v=np.stack((x0+vs[:,1]*step,ds[0]+vs[:,2]*step,706-y0-vs[:,0]*step),axis=1)
np.savez_compressed(A/'face.npz',vertices=v,faces=fs)
src=cv.imread(str(D.parent/'borrowed-minute-review'/'01-the-brake.png'))
cv.imwrite(str(A/'breast.jpg'),src[471:510,1174:1226],[cv.IMWRITE_JPEG_QUALITY,98])

