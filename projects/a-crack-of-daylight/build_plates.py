"""Construct separable colour plates from the five approved key-art references."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import xml.etree.ElementTree as ET
import cv2
import numpy as np
import vtracer

ROOT = Path(__file__).parent
# Silhouettes in a 768 by 512 artboard. Coordinates describe the visible surfaces.
SHAPES = {
    "antler-ferry": [
        ("stag", "90,284 86,183 88,141 113,112 143,91 131,57 142,9 158,10 196,53 225,46 272,38 342,53 393,50 409,52 407,71 392,96 447,105 541,133 625,145 721,185 733,221 698,246 507,254 356,285 290,286 273,342 253,359 207,351 186,314 139,309"),
        ("antler", "306,151 305,127 330,118 368,120 405,127 466,163 512,182 549,185 570,163 581,133 604,119 596,132 584,165 574,189 606,183 634,167 655,140 665,115 663,98 642,87 620,81 618,76 639,77 665,87 678,112 681,139 696,122 705,98 707,79 693,59 701,59 716,75 724,103 723,124 716,145 690,164 672,180 648,194 603,208 538,216 506,223 489,249 472,276 450,304 433,323 457,327 463,343 453,345 432,337 414,335 384,344 351,358 301,369 243,365 257,360 304,359 348,349 379,334 408,316 428,292 448,264 465,229 473,203 453,191 418,163 385,147 353,141 322,159"),
        ("dormouse", "431,321 448,316 450,301 457,296 471,295 482,298 491,295 503,299 512,312 532,324 550,346 555,365 575,366 596,359 614,359 634,375 651,395 661,398 649,401 634,392 615,377 602,372 581,376 557,378 551,401 538,402 537,385 506,390 492,386 492,379 469,354 450,348 442,343 449,338 433,328")
    ],
    "borrowed-minute":[
        ("carved-cuckoo","146,254 152,184 173,130 207,109 246,101 247,89 300,96 274,82 325,88 373,111 376,88 403,99 419,88 449,105 476,115 496,147 506,177 503,204 511,247 513,282 503,282 478,252 452,230 403,213 376,221 339,245 301,262 278,270 288,299 315,308 335,328 338,338 325,338 305,322 284,322 265,298 258,281 227,282 233,304 258,330 283,336 306,343 311,356 305,367 297,368 291,356 278,351 271,365 258,366 263,350 245,348 229,360 219,375 213,374 212,353 226,342 245,334 219,295 205,285 184,300 151,317"),
        ("hatching-egg","454,329 455,300 462,281 476,268 483,279 493,275 502,279 511,263 521,255 511,253 510,243 528,234 548,233 568,239 585,256 596,281 599,311 593,333 552,337 499,333"),
        ("brass-lever","237,394 239,367 247,353 266,347 296,346 323,341 367,329 381,327 387,339 378,350 315,358 281,368 279,390")
    ],
    "lantern-shoal":[
        ("paper-carp","0,0 78,0 99,24 102,39 163,70 208,54 179,42 154,30 127,0 172,0 181,21 215,33 239,13 272,8 316,0 346,12 383,8 421,15 437,27 434,51 412,84 377,106 333,126 318,151 298,153 312,135 263,143 244,174 191,198 164,198 181,179 197,156 146,151 131,163 101,163 76,148 46,149 14,193 0,200 0,137 23,130 47,123 71,127 45,105 19,94 0,91"),
        ("keeper","51,388 72,374 87,366 92,350 101,342 116,341 117,355 133,356 140,349 150,349 149,359 128,380 121,395 134,415 133,432 144,435 144,443 125,444 118,431 106,409 88,426 80,444 87,448 77,454 66,448 71,430 74,419 62,428"),
        ("ferry","563,320 567,302 580,295 582,281 593,273 586,268 599,260 607,253 617,255 625,249 635,213 642,205 643,250 654,260 681,256 695,264 706,278 728,284 733,310 741,318 736,337 704,345 670,344 640,338 615,339 584,364")
    ],
    "crack-of-daylight":[
        ("glass-rim","17,284 33,234 54,173 86,130 107,115 177,103 310,89 485,78 593,79 671,87 704,106 721,142 717,171 704,185 692,167 646,152 572,155 495,173 358,189 231,202 138,227 74,250 46,276"),
        ("inkcaps","503,231 504,212 521,183 547,174 565,180 576,162 600,144 636,136 658,139 681,158 695,190 698,224 684,231 658,218 644,214 629,247 615,286 600,309 603,321 584,321 581,312 565,322 553,316 545,304 539,263 532,237 514,239"),
        ("jewel-beetle","146,255 165,238 194,222 230,211 292,205 316,206 340,208 366,216 390,235 406,239 417,254 436,248 466,231 490,226 491,232 473,236 438,256 427,266 437,281 444,302 475,313 475,319 444,312 427,291 416,271 406,296 394,303 381,295 363,277 345,278 323,267 321,282 339,312 356,333 356,349 348,344 328,317 305,277 285,257 265,259 232,271 209,292 175,319 149,335 144,330 168,312 199,287 212,267 186,278 166,292 159,289 173,267 146,268")
    ],
    "ocean-downstairs":[
        ("bronze-mirror","253,361 300,195 579,149 590,161 564,275 545,350 530,400"),
        ("ray-in-reflection","333,282 344,266 366,254 381,251 406,250 424,245 446,250 477,239 511,218 546,198 550,198 537,222 516,263 506,287 504,317 486,314 460,303 434,309 408,302 381,290 368,278 361,287 350,293 355,281 368,266 348,274 336,290"),
        ("cleaner","585,184 585,174 603,172 628,181 642,195 666,206 686,229 698,260 712,302 707,334 705,358 724,442 721,458 690,460 678,450 674,424 658,377 641,419 628,452 619,469 588,470 586,463 607,445 614,404 633,335 639,305 629,306 623,287 588,304 570,310 556,301 566,286 592,281 611,274 623,249 603,263 580,270 560,278 553,272 558,264 582,249 601,226 600,214 592,209"),
        ("child-and-chair","207,405 219,376 226,365 215,359 213,346 234,345 244,334 239,319 244,302 254,293 272,289 282,297 287,311 281,323 286,331 307,318 316,303 319,290 327,289 328,301 323,313 315,329 299,346 310,363 321,382 339,400 338,425 348,449 355,455 355,465 329,470 314,465 305,478 288,490 273,492 251,478 244,464 229,472 215,472 203,455 201,436")
    ],
}

def matte_for(image, coords):
    points = np.int32([tuple(map(int, pair.split(','))) for pair in coords.split()])
    rough = np.zeros(image.shape[:2], np.uint8)
    cv2.fillPoly(rough,[points],1)
    core = cv2.erode(rough,np.ones((5,5),np.uint8))
    outer = cv2.dilate(rough,np.ones((9,9),np.uint8))
    labels = np.full(rough.shape,cv2.GC_BGD,np.uint8)
    labels[outer>0] = cv2.GC_PR_BGD
    labels[rough>0] = cv2.GC_PR_FGD
    labels[core>0] = cv2.GC_FGD
    models = [np.zeros((1,65),np.float64) for _ in range(2)]
    cv2.grabCut(image,labels,None,*models,3,cv2.GC_INIT_WITH_MASK)
    return np.uint8((labels % 2)*255)

def fitted_plate(image, mask, width, speckle, directory):
    scale=width/768
    frame=cv2.resize(image,(width,round(512*scale)),interpolation=cv2.INTER_AREA)
    frame=cv2.bilateralFilter(frame,7,23,3)
    alpha=cv2.resize(mask,(frame.shape[1],frame.shape[0]),interpolation=cv2.INTER_NEAREST)
    rgba=cv2.cvtColor(frame,cv2.COLOR_BGR2BGRA)
    rgba[:,:,3]=alpha
    rgba[alpha==0]=0
    src=directory/'ink.png'; dst=directory/'ink.svg'
    cv2.imwrite(str(src),rgba)
    vtracer.convert_image_to_svg_py(str(src),str(dst),colormode='color',hierarchical='stacked',mode='spline',filter_speckle=speckle,color_precision=6,layer_difference=27,corner_threshold=65,length_threshold=5.5,max_iterations=6,splice_threshold=45,path_precision=1)
    root=ET.parse(dst).getroot()
    paths=[]
    for item in root:
        if not item.tag.endswith('path'): continue
        d=item.attrib['d'].strip()
        d=re.sub(r'([A-Za-z])\s+',r'\1',d)
        d=re.sub(r'\s+([A-Za-z-])',r'\1',d)
        trans=item.get('transform','')
        paths.append(f'<path fill="{item.get("fill")}" transform="{trans}" d="{d}"/>')
    return f'<g transform="scale({1/scale:.7f})">'+''.join(paths)+'</g>'

def build(p):
    name=p['id']
    reference=name+'-final' if name=='antler-ferry' else name
    image=cv2.imread(str(ROOT/'references'/(reference+'.png')))
    study=cv2.resize(image,(768,512),interpolation=cv2.INTER_AREA)
    masks=[matte_for(study,coords) for _,coords in SHAPES[name]]
    covered=np.zeros_like(masks[0])
    for m in masks: covered=cv2.bitwise_or(covered,m)
    # Extend the surviving local colours behind foreground shapes for small layer edits.
    small=cv2.resize(study,(384,256),interpolation=cv2.INTER_AREA)
    holes=cv2.resize(covered,(384,256),interpolation=cv2.INTER_NEAREST)
    rec=cv2.resize(cv2.inpaint(small,holes,5,cv2.INPAINT_TELEA),(768,512))
    plate=study.copy()
    plate[covered>0]=rec[covered>0]
    with TemporaryDirectory() as directory:
        tmp=Path(directory)
        layers=['<g id="setting">'+fitted_plate(plate,np.full_like(covered,255),688,6,tmp)+'</g>']
        for (part,_),mask in zip(SHAPES[name],masks):
            layers.append(f'<g id="{part}">'+fitted_plate(image,mask,1068,3,tmp)+'</g>')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1024" viewBox="0 0 768 512" role="img" aria-labelledby="title"><title id="title">{p["title"]}</title>'+''.join(layers)+'</svg>'
    dest=ROOT/'vector';dest.mkdir(exist_ok=True)
    (dest/(name+'.svg')).write_text(svg,encoding='utf-8')
    print(name,len(svg),svg.count('<path'),flush=True)

if __name__=='__main__':
    import sys
    cv2.setNumThreads(3)
    for p in json.loads((ROOT/'briefs.json').read_text('utf-8')):
        if len(sys.argv)==1 or p['id'] in sys.argv[1:]: build(p)
