# Atlas für FLAK, Fassung 3.
# Einheitlich: jede Grafik wird in der Größe gerastert, in der sie im Spiel erscheint (TEXD Pixel je Welt-Einheit),
# und die Strichstärke der Vektoren wird so umgerechnet, dass der Umriss überall gleich dick ist.
# Zusätzlich werden die Flugzeuge in Einzelteile zerschnitten (Tragflächen, Bug, Heck, Rumpf) – das sind die Trümmer.
import sys,subprocess,json,io,re,random,math
from PIL import Image,ImageDraw
VEC,SMK,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
TEXD=2.4;LINE=1.05;ASZ=2048;GUT=3
rnd=random.Random(11)
def svg(name,D,px=None):
    px=px or max(24,round(D*TEXD));f=max(.42,min(1.7,LINE*128/(2*D)))
    src=open(f'{VEC}/{name}.svg').read()
    src=re.sub(r'stroke-width="([0-9.]+)"',lambda m:'stroke-width="%.3f"'%(float(m.group(1))*f),src)
    png=subprocess.run(['rsvg-convert','-w',str(px),'-h',str(px),'--keep-aspect-ratio'],input=src.encode(),capture_output=True,check=True).stdout
    im=Image.open(io.BytesIO(png)).convert('RGBA');bg=Image.new('RGBA',(px,px),(0,0,0,0));bg.paste(im,((px-im.width)//2,(px-im.height)//2));return bg
def png(path,px):
    im=Image.open(path).convert('RGBA');im.thumbnail((px,px),Image.LANCZOS);bg=Image.new('RGBA',(px,px),(0,0,0,0));bg.paste(im,((px-im.width)//2,(px-im.height)//2));return bg
items=[]  # (key,image)
UNITS={'drone':('unit_plane_a',48),'runner':('unit_plane_drone',34),'weaver':('unit_plane_bomber',45),'tank':('unit_plane_g',82),'splitter':('unit_plane_double_a',67),'heli':('unit_helicopter_a',56),'mini':('unit_plane_e',30),'airship':('unit_airship_a',156),'bomber':('unit_plane_double_b',136),'gunship':('unit_helicopter_b',116),'carrier':('unit_airship_b',156)}
unit_img={}
for k,(n,D) in UNITS.items():unit_img[k]=svg(n,D);items.append((k,unit_img[k]))
for k,n,D in [('blades','unit_helicopter_blades_a',53),('wing','unit_plane_h',31),('barrel','turret_double',60),('base','turret_base_square',66),('rocket','projectile_rocket_a',26),('p_heal','power_health',32),('p_ice','power_shield',32),('p_boost','power_up',32),('p_bomb','effect_spark',32),('lamp','turret_base',30),('select','selection',56),('muzzle','effect_muzzle',46)]:
    items.append((k,svg(n,D)))
for i,n in enumerate([0,8,16]):items.append((f'puff{i}',png(f'{SMK}/White puff/whitePuff{n:02d}.png',256)))
for i,n in enumerate([0,7,14]):items.append((f'black{i}',png(f'{SMK}/Black smoke/blackSmoke{n:02d}.png',256)))
for i in range(9):items.append((f'exp{i}',png(f'{SMK}/Explosion/explosion{i:02d}.png',256)))
items.append(('flash0',png(f'{SMK}/Flash/flash00.png',256)))
# ---- Luftschiff-Gerippe: gleiche Zeichnung ohne Hülle, nur Umriss und Spanten, kräftiger gezeichnet
def skeleton(name,D):
    global VEC
    src=open(f'{VEC}/{name}.svg').read().replace('fill="#FFFFFF"','fill="none"').replace('stroke="#B2B7BB"','stroke="#8d8f88"').replace('stroke="#2A2A2A"','stroke="#8d8f88"')
    src=re.sub(r'stroke-width="([0-9.]+)"',lambda m:'stroke-width="%.3f"'%(float(m.group(1))*1.6),src)
    open('/tmp/_sk.svg','w').write(src);v=VEC;VEC='/tmp';im=svg('_sk',D);VEC=v;return im
items.append(('airship_sk',skeleton('unit_airship_a',156)));items.append(('carrier_sk',skeleton('unit_airship_b',156)))
# ---- Einschlagkrater: Umriss mit unruhigem Rand; die Form selbst steckt in der Normal Map
import numpy as _np
_yy,_xx=_np.mgrid[0:128,0:128];_ang=_np.arctan2(_yy-64,_xx-64);CR=_np.hypot(_xx-64,_yy-64)/64*(1+.06*_np.sin(_ang*5+1)+.04*_np.sin(_ang*9+2))
_c=_np.zeros((128,128,4),_np.uint8);_c[...,:3]=(22,19,16);_c[...,3]=(_np.clip((1-CR)/.2,0,1)*255).astype(_np.uint8)
items.append(('crater',Image.fromarray(_c,'RGBA')))
# ---- Flugzeuge in Teile schneiden: gezackte Schnittlinien, jedes Teil auf seinen Umriss beschnitten
parts={}
def jag(p0,p1,n=6,amp=.035):
    pts=[]
    for i in range(n+1):
        t=i/n;x=p0[0]+(p1[0]-p0[0])*t;y=p0[1]+(p1[1]-p0[1])*t
        if 0<i<n:x+=rnd.uniform(-amp,amp);y+=rnd.uniform(-amp,amp)
        pts.append((x,y))
    return pts
def cut(key,im,polys):
    S=im.width;out=[]
    for pi,poly in enumerate(polys):
        mask=Image.new('L',(S,S),0);ImageDraw.Draw(mask).polygon([(x*S,y*S) for x,y in poly],fill=255)
        r,g,b,a=im.split();a2=Image.composite(a,Image.new('L',(S,S),0),mask);bb=a2.getbbox()
        if not bb or (bb[2]-bb[0])*(bb[3]-bb[1])<S*S*.01:continue
        piece=Image.merge('RGBA',(r,g,b,a2)).crop(bb);k=f'{key}_p{len(out)}'
        items.append((k,piece));out.append({'k':k,'fw':round(piece.width/S,4),'fh':round(piece.height/S,4),'ox':round((bb[0]+bb[2])/2/S-.5,4),'oy':round((bb[1]+bb[3])/2/S-.5,4)})
    parts[key]=out
for k in UNITS:
    if k in('airship','carrier'):
        polys=[]
        xs=[0,.36,.64,1];ys=[0,.3,.55,.78,1]
        for j in range(4):
            for i in range(3):
                polys.append([(xs[i],ys[j]),(xs[i+1],ys[j])]+jag((xs[i+1],ys[j]),(xs[i+1],ys[j+1]),4)[1:]+jag((xs[i+1],ys[j+1]),(xs[i],ys[j+1]),4)[1:]+[(xs[i],ys[j])])
    else:
        a,b,c,d=.37+rnd.uniform(-.03,.03),.63+rnd.uniform(-.03,.03),.4+rnd.uniform(-.04,.04),.62+rnd.uniform(-.04,.04)
        L=jag((a,0),(a,1));Rr=jag((b,0),(b,1));T=jag((a,c),(b,c),4,.025);B=jag((a,d),(b,d),4,.025)
        polys=[[(0,0)]+L+[(0,1)],                     # linke Tragfläche
               Rr+[(1,1),(1,0)],                       # rechte Tragfläche
               [(a,0),(b,0)]+T[::-1],                  # Bug
               T+B[::-1],                              # Rumpf
               B+[(b,1),(a,1)]]                        # Heck
    cut(k,unit_img[k],polys)
# ---- packen: nach Höhe sortiert in Zeilen
items.sort(key=lambda t:-t[1].height)
atlas=Image.new('RGBA',(ASZ,ASZ),(0,0,0,0));meta={};x=y=GUT;rowh=0
for k,im in items:
    if x+im.width+GUT>ASZ:x=GUT;y+=rowh+GUT;rowh=0
    if y+im.height+GUT>ASZ:raise SystemExit('Atlas voll bei '+k)
    atlas.paste(im,(x,y));meta[k]=[x,y,im.width,im.height];x+=im.width+GUT;rowh=max(rowh,im.height)
atlas.save(f'{OUT}/atlas.png',optimize=True);json.dump({'s':meta,'p':parts},open(f'{OUT}/atlas.json','w'),separators=(',',':'))
bg=Image.new('RGBA',atlas.size,(70,68,54,255));bg.alpha_composite(atlas);bg.convert('RGB').resize((820,820)).save(f'{OUT}/atlas_preview.png')
print(len(meta),'Grafiken, belegt bis Zeile',y+rowh,'von',ASZ,'| Teile:',{k:len(v) for k,v in parts.items()})

# ---- Normal Map: Höhe aus der Silhouette (gewölbt vom Rand zur Mitte), Striche als feine Rillen; Rauch als weiche Kugel
import numpy as np,cv2
A=np.asarray(atlas,dtype=np.float32)/255;al=A[...,3]
dt=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,5)
cap=13.;d=np.clip(dt/cap,0,1);h=np.sqrt(1-(1-d)**2)*cap*.7
h+=cv2.GaussianBlur(A[...,:3].mean(2)*al,(0,0),1.1)*2.6
for k,(x,y,w,hh) in meta.items():
    if k.startswith(('puff','black')):h[y:y+hh,x:x+w]=cv2.GaussianBlur(al[y:y+hh,x:x+w],(0,0),7)*46
x,y,w,hh=meta['crater'];h[y:y+hh,x:x+w]=-np.clip(1-(CR/.6)**2,0,1)*24+np.exp(-((CR-.68)/.13)**2)*11
h=cv2.GaussianBlur(h,(0,0),1.2)
gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
n=np.dstack([-gx,-gy,np.full_like(h,.9)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
n8=cv2.resize(((n*.5+.5)*255).astype(np.uint8),(ASZ//2,ASZ//2),interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{OUT}/atlas_n.jpg',n8[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,88])
