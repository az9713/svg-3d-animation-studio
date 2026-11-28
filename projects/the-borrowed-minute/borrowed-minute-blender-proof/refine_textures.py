"""Repair only surfaces hidden by the adult bill, eyelids and foreground wing."""
from pathlib import Path
import cv2 as cv,numpy as np
D=Path(__file__).resolve().parent;A=D/'assets';im=cv.imread(str(A/'approved-embrace.jpg'))
h,w=im.shape[:2]; y,x=np.indices((h,w),dtype='float32')
def blend(a,b,weight):return cv.blendLinear(a,b,(1-weight).astype('float32'),weight.astype('float32'))
def feather(poly,r):
 m=np.zeros((h,w),np.uint8);cv.fillPoly(m,[np.int32(poly)],255)
 return cv.GaussianBlur(m,(0,0),r).astype('float32')/255
# Continuous patches from adjacent real down, with feathered seams.
m=feather([(756,308),(818,302),(820,327),(820,361),(800,369),(784,349),(771,332)],3)
patch=cv.remap(im,(849+(x-799)*.47).astype('float32'),(342+(y-317)*.81).astype('float32'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
face=blend(im,patch,m)
m=feather([(698,395),(725,399),(753,418),(780,428),(820,442),(861,451),(906,451),(913,471),(712,477)],2.1)
patch=cv.remap(im,(838+(x-786)*.61).astype('float32'),(419+(y-432)*.37).astype('float32'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
face=blend(face,patch,m)
cv.imwrite(str(A/'chick-face.jpg'),face,[cv.IMWRITE_JPEG_QUALITY,98])
m=np.zeros((h,w),np.uint8)
for pts in [[(802,393),(807,383),(818,377),(830,377),(843,381),(845,387),(829,384),(817,386)],[(727,400),(731,391),(742,387),(752,391),(753,398),(741,395),(733,397)]]:
 cv.fillPoly(m,[np.int32(pts)],255)
openface=cv.inpaint(face,cv.dilate(m,np.ones((5,5),np.uint8)),3,cv.INPAINT_TELEA)
cv.imwrite(str(A/'awake.jpg'),openface,[cv.IMWRITE_JPEG_QUALITY,98])
# One continuous patch of body feathers under the hinged wing.
body=cv.imread(str(A/'torso.jpg'));mask=(np.max(np.abs(body.astype('int16')-im.astype('int16')),axis=2)>16).astype('uint8')*255
mask=cv.dilate(mask,np.ones((9,9),np.uint8));mask=cv.GaussianBlur(mask,(11,11),2)/255.
patch=cv.remap(im,(370+(x-480)*.59).astype('float32'),(277+(y-345)*.58).astype('float32'),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
cv.imwrite(str(A/'torso.jpg'),blend(im,patch,mask),[cv.IMWRITE_JPEG_QUALITY,97])
cv.imwrite(str(A/'down.jpg'),im[366:415,845:877],[cv.IMWRITE_JPEG_QUALITY,98])

