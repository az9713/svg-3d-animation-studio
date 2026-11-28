from pathlib import Path
import os
import numpy as np
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
reference=D.parent/'daylight-keyframes/01-the-gap.png'
if reference.is_file() and not (D/'woodland.jpg').is_file():
 with Image.open(reference) as im:
  w,h=im.size
  im.crop((int(.57*w),0,w,int(.47*h))).resize((1280,720)).filter(ImageFilter.GaussianBlur(5)).save(D/'woodland.jpg',quality=94)
with sync_playwright() as p:
 chrome=Path(os.getenv('CHROME_PATH','C:/Program Files/Google/Chrome/Application/chrome.exe'))
 b=p.chromium.launch(**({'executable_path':str(chrome)} if chrome.is_file() else {}))
 page=b.new_page(viewport={'width':1024,'height':512},device_scale_factor=1)
 page.goto((D/'leaf.svg').as_uri())
 page.screenshot(path=str(D/'leaf.png'),omit_background=True)
 b.close()
im=Image.open(D/'leaf.png').convert('RGBA');ar=np.asarray(im)[:,:,3]
import json
rows=[]
for x in range(0,1024,8):
 ys=np.where(ar[:,x]>80)[0]
 if len(ys):rows.append([x/1024,ys[0]/512,ys[-1]/512])
rows=[[float(v) for v in row] for row in rows];rows.append([1,.476,.481])
(D/'leaf-outline.json').write_text(json.dumps(rows))
