"""Extract evidence directly from the encoded film."""
import subprocess,io,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent.parent
sheet=Image.new('RGB',(1200,504),(30,30,26));draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',17)
except OSError:font=ImageFont.load_default()
for i,(n,title) in enumerate([(199,'On the branch'),(213,'Push-off'),(223,'Clearing the oak'),(235,'Crossing the frame'),(251,'Empty autumn perch'),(348,'Empty winter perch')]):
    png=subprocess.check_output(['ffmpeg','-v','error','-i',str(p/'The Hollow Year.mp4'),'-vf',f'select=eq(n\\,{n-1})','-frames:v','1','-f','image2pipe','-vcodec','png','pipe:1'])
    im=Image.open(io.BytesIO(png)).convert('RGB');x=(i%3)*400;y=(i//3)*252
    sheet.paste(im.resize((400,225),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+8,y+228),f'{(n-1)/24:.2f}s   {title}',fill=(246,235,210),font=font)
sheet.save(p/'proofs/autumn-departure.jpg',quality=94)
