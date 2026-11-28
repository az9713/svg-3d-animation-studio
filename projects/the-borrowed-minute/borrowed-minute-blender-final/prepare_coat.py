"""Lay the approved chick's cheek and breast detail along the new breast surface."""
from pathlib import Path
import cv2 as cv,numpy as np
D=Path(__file__).resolve().parent
r=D.parent/'borrowed-minute-review'
img=cv.imread(str(r/'03-the-answer.png'));breast=cv.imread(str(r/'01-the-brake.png'))
sz=512;y,x=np.indices((sz,sz),dtype='float32')
u=(x+.5)/sz*2-1;v=(y+.5)/sz
# The original cheek has continuous cream tips, darker roots and naturally curved barbs.
# Mirror their outward lay across the breastbone and bend it downward towards the belly.
sx=1078+83*np.sqrt(u*u+.006)+4*np.sin(v*5+u*2)
sy=530+38*v+7*v*v+4*u*u
coat=cv.remap(img,sx,sy,cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT).astype('float32')
q=cv.remap(breast,1175+np.float32(39*(u+1)/2),np.float32(479+33*v),cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT).astype('float32')
detail=q-cv.GaussianBlur(q,(0,0),3)
shade=1.05-.16*v+.04*(1-u*u)
coat=coat*shade[:,:,None]+detail*.55
cv.imwrite(str(D/'golden-breast.png'),np.uint8(np.clip(coat,0,255)))

