"""Controls for the photographed feather fan, clock casing, and facial performance."""
import cv2 as cv
import numpy as np

def eye(im,reference,xy,width,height,openness,s):
    if openness<=.008:return
    x,y=np.array(xy)*s
    # A real eye and surrounding down from the same chick in its first approved pose.
    src=reference[round(414*s):round(448*s),round(1188*s):round(1222*s)]
    w,h=max(3,round(width*s)),max(3,round(height*s*openness))
    patch=cv.resize(src,(w,h),interpolation=cv.INTER_CUBIC)
    yy,xx=np.mgrid[:h,:w]
    radius=((xx-(w-1)/2)/(w*.51))**2+((yy-(h-1)/2)/(h*.51))**2
    m=(np.clip((1-radius)*3,0,1)*min(1,openness*4)).astype('float32')
    x0,y0=round(x-w/2),round(y-h/2)
    roi=im[y0:y0+h,x0:x0+w]
    im[y0:y0+h,x0:x0+w]=cv.blendLinear(roi,patch,1-m,m)

