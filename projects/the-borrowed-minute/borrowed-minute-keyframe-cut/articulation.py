"""Deform outlines together so that both faces of the cap share one moving silhouette."""
import cv2 as cv
import numpy as np

CLOSED=[(1150,548),(1156,524),(1170,501),(1190,476),(1216,452),(1242,439),(1274,431),(1304,434),(1335,445),(1360,464),(1379,490),(1391,518),(1394,547),(1373,540),(1357,559),(1336,546),(1323,559),(1303,545),(1281,558),(1262,544),(1246,564),(1221,545),(1200,557),(1181,543),(1164,555)]
OPEN=[(1271,408),(1287,399),(1305,394),(1327,391),(1348,395),(1371,406),(1391,425),(1405,451),(1413,480),(1417,513),(1417,544),(1407,570),(1388,588),(1369,585),(1350,589),(1340,573),(1318,572),(1324,549),(1303,544),(1312,522),(1311,509),(1295,499),(1298,477),(1279,460),(1290,438)]
class ShellTurn:
    def __init__(self,closed,opened,scale):
        self.images=[closed,opened]
        self.scale=scale
        self.outlines=[np.float32(k)*scale for k in (CLOSED,OPEN)]
        self.points=[np.vstack([p,p.mean(axis=0)]) for p in self.outlines]
        # Fan around an interior point keeps every jagged edge paired with its mate.
        self.tris=[(i,(i+1)%len(CLOSED),len(CLOSED)) for i in range(len(CLOSED))]
    def draw(self,bg,a):
        p0,p1=self.points
        dst=p0*(1-a)+p1*a
        dst[:,1]-=np.sin(a*np.pi)*17*self.scale
        x,y,w,h=cv.boundingRect(dst)
        x-=2;y-=2;w+=4;h+=4
        q=dst-[x,y]
        colors=[]
        for image,src in zip(self.images,self.points):
            out=np.zeros((h,w,3),np.uint8)
            for ids in self.tris:
                ids=list(ids); v=np.float32(q[ids])
                tr=cv.getAffineTransform(src[ids],v)
                part=cv.warpAffine(image,tr,(w,h))
                tri=np.zeros((h,w),np.uint8)
                cv.fillConvexPoly(tri,np.int32(np.round(v)),255)
                cv.copyTo(part,tri,out)
            colors.append(out)
        col=cv.addWeighted(colors[0],1-a,colors[1],a,0)
        m=np.zeros((h,w),np.uint8)
        cv.fillPoly(m,[np.int32(np.round(q[:-1]))],255)
        m=cv.GaussianBlur(m,(3,3),.55).astype('float32')/255
        roi=bg[y:y+h,x:x+w]
        bg[y:y+h,x:x+w]=cv.blendLinear(roi,col,1-m,m)
        return bg

