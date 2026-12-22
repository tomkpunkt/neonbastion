# Schneidet 12 Rangabzeichen in aufsteigender Folge aus den vier Farb-Bögen (Bronze, Silber, Gold, Schwarz).
import sys,subprocess,io
from PIL import Image
SRC,OUT=sys.argv[1],sys.argv[2]
PICK=[(1,0),(1,1),(1,2),(1,3),(1,7),(1,4),(1,5),(1,6),(1,8),(2,9),(2,10),(2,12)]
T=64;sheet=Image.new('RGBA',(T*len(PICK),T*4),(0,0,0,0))
for row,c in enumerate(['bronze','silver','gold','black']):
    png=subprocess.run(['rsvg-convert','-w',str(13*T),f'{SRC}/ranks_{c}.svg'],capture_output=True,check=True).stdout
    im=Image.open(io.BytesIO(png)).convert('RGBA')
    for i,(r,col) in enumerate(PICK):sheet.paste(im.crop((col*T,r*T,col*T+T,r*T+T)),(i*T,row*T))
sheet.save(f'{OUT}/ranks.png',optimize=True)
bg=Image.new('RGBA',sheet.size,(70,68,54,255));bg.alpha_composite(sheet);bg.convert('RGB').save(f'{OUT}/ranks_preview.png');print(sheet.size)
