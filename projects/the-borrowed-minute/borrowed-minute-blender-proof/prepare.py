"""Build closed relief volumes and camera-registered UVs from the approved pose."""
from pathlib import Path
import numpy as np, cv2 as cv
from skimage.measure import marching_cubes
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parent
A=D/'assets'; R=D.parent/'borrowed-minute-review'
im=cv.resize(cv.imread(str(R/'03-the-answer.png')),(1254,706),interpolation=cv.INTER_AREA)
cv.imwrite(str(A/'approved-embrace.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,98])
# SVG paths are edited in the same coordinates as the photographed reference.
paths={
'body':[(216,485),(225,416),(219,403),(229,385),(235,349),(230,345),(246,314),(272,276),(271,265),(295,235),(315,218),(307,213),(339,181),(358,165),(390,152),(385,145),(403,128),(425,122),(432,113),(449,101),(505,79),(575,78),(622,111),(643,163),(631,212),(592,245),(574,296),(558,339),(539,383),(490,424),(434,447),(386,459),(346,442),(327,436),(314,452),(308,431),(281,453),(274,446),(248,473)],
'head':[(432,124),(452,99),(443,93),(473,78),(493,73),(491,60),(522,53),(539,50),(539,29),(568,41),(599,43),(595,18),(623,25),(650,37),(650,17),(681,29),(666,14),(701,30),(696,13),(725,28),(743,38),(750,36),(777,59),(793,79),(807,113),(815,144),(819,178),(812,216),(808,244),(799,257),(807,288),(814,338),(813,359),(804,357),(784,317),(762,288),(739,259),(716,252),(685,241),(665,227),(635,219),(620,218),(593,240),(563,247),(529,231),(505,202),(473,189),(444,187),(457,162),(412,176),(424,154),(398,165),(411,141)],
'wing':[(405,396),(413,365),(404,375),(411,342),(423,310),(441,278),(463,259),(493,238),(519,229),(546,232),(558,243),(568,260),(591,287),(617,311),(657,335),(714,377),(718,389),(684,384),(747,419),(803,446),(862,466),(942,486),(937,495),(903,508),(864,517),(877,528),(876,534),(838,546),(800,551),(813,561),(797,570),(749,577),(698,573),(708,581),(705,590),(684,590),(647,578),(610,554),(620,569),(595,556),(566,534),(537,506),(534,530),(516,512),(487,475),(484,493),(470,473),(455,439),(451,462),(438,439),(428,407),(423,435),(415,427)],
'face':[(718,413),(718,391),(722,365),(734,344),(753,328),(778,322),(792,319),(809,318),(827,319),(842,315),(862,330),(881,350),(896,377),(901,404),(896,427),(883,444),(855,455),(825,462),(792,455),(758,443),(730,430)],
'leg':[(308,418),(328,414),(350,451),(378,482),(399,495),(427,507),(452,524),(468,541),(465,553),(456,560),(458,544),(438,533),(425,526),(434,539),(429,560),(422,569),(422,548),(416,542),(409,540),(399,532),(381,531),(359,540),(339,556),(333,572),(324,568),(321,554),(325,537),(338,523),(359,513),(369,505),(354,491),(330,460)],
'trim':[(0,603),(10,579),(49,579),(34,554),(45,542),(78,559),(78,533),(99,520),(115,523),(129,503),(144,485),(160,486),(162,502),(190,474),(203,466),(205,490),(200,516),(221,503),(236,514),(229,544),(211,571),(232,552),(242,549),(231,582),(212,603),(246,591),(263,597),(239,615),(273,610),(283,620),(255,631),(306,643),(322,669),(347,675),(354,705),(0,705)]}
svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',viewBox='0 0 1254 706')
for n,p in paths.items():ET.SubElement(svg,'polygon',id=n,points=' '.join(f'{x},{y}' for x,y in p),fill='none',stroke='#cc6738')
ET.indent(svg);ET.ElementTree(svg).write(D/'carving.svg')
def refine(source,points,reach=6):
    m=np.zeros(source.shape[:2],np.uint8);cv.fillPoly(m,[np.array(points,'int32')],255)
    k=cv.getStructuringElement(cv.MORPH_ELLIPSE,(reach*2+1,reach*2+1))
    g=np.zeros_like(m);g[cv.dilate(m,k)>0]=2;g[m>0]=3;g[cv.erode(m,k)>0]=1
    cv.grabCut(source,g,None,np.zeros((1,65),float),np.zeros((1,65),float),3,cv.GC_INIT_WITH_MASK)
    return np.uint8(g%2)*255
xml=ET.parse(D/'carving.svg')
masks={e.get('id'):refine(im,[tuple(map(int,p.split(','))) for p in e.get('points').split()],4) for e in xml.getroot()}
# Paint the previously hidden cheek and crown using real down from the approved chick.
face=im.copy()
for y in range(310,470):
 for x in range(715,910):
    if x>773 and x<821 and y<367:
        sx=int(min(879,835+(822-x)*.43));face[y,x]=im[max(326,y),sx]
    if y>408+.39*(x-717):
        face[y,x]=im[min(430,max(365,402+(y-425)//3)),int(860+(x%15))]
cv.imwrite(str(A/'chick-face.jpg'),face,[cv.IMWRITE_JPEG_QUALITY,98])
# Restore the timber hidden under the shoulder when the wing lifts.
body=im.copy()
for y,x in zip(*np.where((masks['wing']>0)&(masks['body']>0))):
    body[y,x]=im[int(246+(y%66)),int(350+(x%55))]
cv.imwrite(str(A/'torso.jpg'),body,[cv.IMWRITE_JPEG_QUALITY,97])
# Regular 3D isosurfaces. Both front and rear skins close at the silhouette.
for name,depth in [('body',86),('head',68),('wing',18),('face',59),('leg',11),('trim',14)]:
    m=masks[name]
    x0,y0,w,h=cv.boundingRect(m);pad=7;x0-=pad;y0-=pad;w+=2*pad;h+=2*pad
    step=3 if name!='leg' else 2
    xs=np.arange(x0,x0+w+step,step);ys=np.arange(y0,y0+h+step,step)
    m=np.pad(m,((12,12),(12,12)))
    di=cv.distanceTransform(m,cv.DIST_L2,5)-cv.distanceTransform(255-m,cv.DIST_L2,5)
    dist=di[np.ix_(np.clip(ys+12,0,m.shape[0]-1),np.clip(xs+12,0,m.shape[1]-1))]
    t=np.maximum(dist,0)/max(8,dist.max())
    half=depth*np.sqrt(np.minimum(1,t)*(2-np.minimum(1,t)))
    if name=='wing':
        g=cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype('float32')
        relief=g-cv.GaussianBlur(g,(0,0),6)
        half+=(np.clip(relief[np.ix_(np.clip(ys,0,705),np.clip(xs,0,1253))],-45,45)*.084)*np.minimum(1,t*5)
    ds=np.arange(-depth-8,depth+10,step)
    field=np.minimum(half[:,:,None]-np.abs(ds)[None,None,:],dist[:,:,None])
    vs,fs,_,_=marching_cubes(field.astype('float32'),level=0)
    v=np.stack((x0+vs[:,1]*step,ds[0]+vs[:,2]*step,706-y0-vs[:,0]*step),axis=1)
    np.savez_compressed(A/(name+'.npz'),vertices=v,faces=fs)
cv.imwrite(str(A/'wood.jpg'),im[65:290,1165:1230])
cv.imwrite(str(A/'down.jpg'),im[360:406,846:875])
cv.imwrite(str(A/'nest-wood.jpg'),im[552:581,927:1049])
print('Closed 3D carvings and textures prepared.')

