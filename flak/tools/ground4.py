# Gelände für FLAK: erdige Wiese mit Feldwegen, Betonstellung, Wald, Lager und Kratern – gedeckt wie eine Luftaufnahme.
import sys,subprocess,io,random,math,re
import json,cv2
import numpy as np
from PIL import Image,ImageChops,ImageFilter,ImageDraw
VEC,OUT=sys.argv[1],sys.argv[2]
WORLD=1344;SZ=2560;K=SZ/WORLD;LINE=1.05;rnd=random.Random(1944);np.random.seed(1944)
def svg(name,D):
    px=max(16,round(D*K));f=max(.42,min(1.7,LINE*128/(2*D)))
    src=re.sub(r'stroke-width="([0-9.]+)"',lambda m:'stroke-width="%.3f"'%(float(m.group(1))*f),open(f'{VEC}/{name}.svg').read())
    png=subprocess.run(['rsvg-convert','-w',str(px),'-h',str(px),'--keep-aspect-ratio'],input=src.encode(),capture_output=True,check=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')
def tint(im,col):
    r,g,b,a=im.split();rgb=ImageChops.multiply(Image.merge('RGB',(r,g,b)),Image.new('RGB',im.size,col));rgb.putalpha(a);return rgb
def noise(scale,amp=1.):   # weiches Rauschen in [−amp, amp]
    n=max(2,SZ//scale);a=np.random.rand(n+2,n+2).astype(np.float32)
    im=Image.fromarray((a*255).astype(np.uint8)).resize((SZ,SZ),Image.BICUBIC)
    return (np.asarray(im,dtype=np.float32)/127.5-1)*amp
yy,xx=np.mgrid[0:SZ,0:SZ].astype(np.float32);cx=cy=SZ/2
# Grund: Wiese in gedecktem Oliv, fleckig
n1=noise(420);n2=noise(150,.6);n3=noise(40,.35);n4=np.asarray(Image.fromarray(((noise(6,.5)+1)*127.5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)),np.float32)/127.5-1
t=np.clip(.5+.5*(n1+n2*.7+n3*.5),0,1)[...,None]
grass=np.array([78,84,54],np.float32)*(1-t)+np.array([104,104,70],np.float32)*t
dry=np.clip((noise(300)+noise(90,.5)-.25)*1.6,0,1)[...,None]
img=grass*(1-dry*.7)+np.array([124,108,78],np.float32)*dry*.7
img*=1+n4[...,None]*.35
# feine Struktur: Grasnarbe, dunkle Büschel, helle Steine – und ein Höhenfeld für die Beleuchtung
fine=cv2.GaussianBlur(np.random.rand(SZ,SZ).astype(np.float32),(0,0),.9)-.5
img*=1+fine[...,None]*.3
H=n4*.7+n3*2+fine*2
dots=np.zeros((SZ,SZ),np.float32)
for i in range(5200):
    x=rnd.randrange(SZ);y=rnd.randrange(SZ);cv2.circle(dots,(x,y),rnd.choice([1,1,1,2]),-rnd.uniform(.3,.8),-1,cv2.LINE_AA)
for i in range(1500):
    x=rnd.randrange(SZ);y=rnd.randrange(SZ);cv2.ellipse(dots,(x,y),(rnd.randint(1,2),rnd.randint(1,2)),rnd.randint(0,180),0,360,rnd.uniform(.5,1.2),-1,cv2.LINE_AA)
dots=cv2.GaussianBlur(dots,(0,0),.7)
img*=1+np.clip(dots,-1,0)[...,None]*.35;img+=np.clip(dots,0,2)[...,None]*np.array([46,44,40],np.float32);H+=dots*4
# Feldwege: zwei geschwungene Wege, die an der Stellung zusammenlaufen
road=np.zeros((SZ,SZ),np.float32)
def path(pts,w):
    m=Image.new('L',(SZ,SZ),0);d=ImageDraw.Draw(m);P=[(x*K,y*K) for x,y in pts];d.line(P,fill=255,width=int(w*K),joint='curve')
    for x,y in P:d.ellipse((x-w*K/2,y-w*K/2,x+w*K/2,y+w*K/2),fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(5*K)),np.float32)/255
def curve(a,b,bend,n=40):
    pts=[]
    for i in range(n+1):
        u=i/n;x=a[0]+(b[0]-a[0])*u;y=a[1]+(b[1]-a[1])*u;o=math.sin(u*math.pi)*bend;dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
        pts.append((x-dy/L*o,y+dx/L*o))
    return pts
C=WORLD/2
for a,b,bend in [((-40,300),(C,C),70),((C,C),(WORLD+40,980),-80),((C,C),(420,WORLD+40),60),((C,C),(900,-40),50)]:
    road=np.maximum(road,path(curve(a,b,bend),40))
H-=road*5
rn=np.clip(road*(1+noise(60,.25)),0,1)[...,None]
img=img*(1-rn*.85)+np.array([126,108,80],np.float32)*(1+n4[...,None]*1.5)*rn*.85
# Fahrspuren
tr=np.zeros((SZ,SZ),np.float32)
for a,b,bend in [((-40,300),(C,C),70),((C,C),(WORLD+40,980),-80),((C,C),(420,WORLD+40),60),((C,C),(900,-40),50)]:
    for off in (-9,9):tr=np.maximum(tr,path(curve((a[0],a[1]+off),(b[0],b[1]+off),bend),3.5))
img*=(1-tr*.3)[...,None];H-=tr*4
# festgetretener Platz um die Stellung
d=np.hypot(xx-cx,yy-cy)/K
yard=np.clip(1-(d-150)/60,0,1)*np.clip(.75+noise(120,.35),0,1)
img=img*(1-yard[...,None]*.7)+np.array([118,104,80],np.float32)*yard[...,None]*.7
# Krater: dunkle Mulde, heller Rand
for i in range(26):
    while True:
        x=rnd.uniform(60,WORLD-60);y=rnd.uniform(60,WORLD-60)
        if math.hypot(x-C,y-C)>120:break
    r=rnd.uniform(9,26)*K;dd=np.hypot(xx-x*K,yy-y*K)/r
    img*=(1-np.clip(1-dd,0,1)**1.5*.5)[...,None];img+=(np.exp(-((dd-1.05)/.16)**2)*14)[...,None];H+=-np.clip(1-dd,0,1)**1.5*r*.45+np.exp(-((dd-1.05)/.16)**2)*r*.14
g=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert('RGBA')
MOON=(.8,.6)   # Mondschatten fallen nach rechts unten
def paste(im,x,y,rot=0,shadow=3,hk=8):
    if rot:im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    px,py=int(x*K-im.width/2),int(y*K-im.height/2)
    if px<0 or py<0 or px+im.width>SZ or py+im.height>SZ:return
    a=np.asarray(im.split()[3],np.float32)/255;h,w=a.shape
    if shadow:
        L=int(shadow*K);acc=np.zeros((h+L,w+L),np.float32)
        for s in range(0,L,2):
            ox,oy=int(s*MOON[0]),int(s*MOON[1]);acc[oy:oy+h,ox:ox+w]=np.maximum(acc[oy:oy+h,ox:ox+w],a*(1-.55*s/L))
        acc=cv2.GaussianBlur(acc,(0,0),1.3*K)*.5
        if px+w+L<=SZ and py+h+L<=SZ:
            sh=Image.new('RGBA',(w+L,h+L),(6,8,10,0));sh.putalpha(Image.fromarray((acc*255).astype(np.uint8)));g.alpha_composite(sh,(px,py))
    g.alpha_composite(im,(px,py))
    dt=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5);c=hk*K
    hh=np.sqrt(1-(1-np.clip(dt/c,0,1))**2)*c*.8+np.asarray(im.convert('L'),np.float32)/255*3
    H[py:py+h,px:px+w]=H[py:py+h,px:px+w]*(1-a)+hh*a
free=lambda x,y:math.hypot(x-C,y-C)>205 and road[min(SZ-1,int(y*K)),min(SZ-1,int(x*K))]<.25
placed=[]
def spot(minc,sep,xr=(40,WORLD-40),yr=(40,WORLD-40)):
    for _ in range(400):
        x=rnd.uniform(*xr);y=rnd.uniform(*yr)
        if math.hypot(x-C,y-C)>minc and free(x,y) and all(math.hypot(x-a,y-b)>sep+s for a,b,s in placed):return x,y
    return None
LIG=[]
# Lager und Gebäude nahe den Wegen
for name,D,col in [('building_hangar',96,(150,146,126)),('building_factory',100,(144,134,118)),('building_tent',58,(142,138,98)),('building_tent',58,(136,134,96)),('building_tent',54,(146,140,104)),('building_outpost',70,(138,126,104)),('building_house',72,(150,132,110)),('building_oil',52,(128,124,112)),('building_oil',48,(122,118,108))]:
    p=spot(230,D*.55)
    if p:paste(tint(svg(name,D),col),*p,0,9,10);placed.append((p[0],p[1],D*.5));LIG.append([round(p[0]-C),round(p[1]-C),D])
for name,D in [('unit_tank',58),('unit_tank',58),('unit_small_tank_tracks',44),('unit_small_tank_wheels',44),('unit_small_tank_wheels',42)]:
    p=spot(215,34)
    if p:paste(tint(svg(name,D),(120,126,96)),*p,rnd.randint(0,359),5,5);placed.append((p[0],p[1],D*.5))
# Wald: jede Gruppe mit eigenem Farbton – von Blaugrün über Oliv bis Herbstbraun
PAL=[(74,96,58),(58,86,74),(92,98,54),(112,94,56),(50,72,50),(86,106,68),(128,102,58),(64,92,84)]
trees=[]
for i in range(15):
    p=spot(260,60)
    if not p:continue
    n=rnd.randint(5,13);R0=rnd.uniform(40,95);pal=rnd.choice(PAL)
    for j in range(n):
        a=rnd.random()*6.283;r=R0*math.sqrt(rnd.random());x,y=p[0]+math.cos(a)*r,p[1]+math.sin(a)*r
        if free(x,y) and all(math.hypot(x-a2,y-b2)>s+14 for a2,b2,s in placed):trees.append((x,y,pal if rnd.random()<.8 else rnd.choice(PAL)))
    placed.append((p[0],p[1],R0*.6))
for i in range(40):
    p=spot(215,10)
    if p:trees.append((p[0],p[1],rnd.choice(PAL)))
trees.sort(key=lambda p:p[1])
for x,y,pal in trees:
    D=rnd.uniform(40,62);c=rnd.uniform(.85,1.1)
    paste(tint(svg(rnd.choice(['tree','tree_forest','tree_pine','tree_pines','trees','tree_small','tree_pine','tree_forest']),D),tuple(int(min(255,v*c*rnd.uniform(.93,1.07))) for v in pal)),x,y,0,13,D*.22)
# Betonstellung in der Mitte
for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:paste(tint(svg('terrain_platform_center',96),(132,128,116)),C+dx*88,C+dy*88,0,0,2)
paste(tint(svg('terrain_platform_center',124),(150,146,132)),C,C,0,4,2.5)
out=g.convert('RGB')
out.save(f'{OUT}/ground.jpg',quality=84)
Hs=cv2.GaussianBlur(H,(0,0),1.1);gx=cv2.Sobel(Hs,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(Hs,cv2.CV_32F,0,1,ksize=3)/8
n=np.dstack([-gx,-gy,np.full_like(Hs,1.)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
n8=cv2.resize(((n*.5+.5)*255).astype(np.uint8),(SZ//2,SZ//2),interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{OUT}/ground_n.jpg',n8[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,86])
json.dump(LIG,open(f'{OUT}/ground.json','w'))
# kachelbare Feinstruktur: rg = Neigung, b = Helligkeit
r=np.random.rand(256,256).astype(np.float32)
R3=np.tile(r,(3,3));d=(cv2.GaussianBlur(R3,(0,0),.7)*.7+cv2.GaussianBlur(R3,(0,0),2.2)*.3)[256:512,256:512];d=(d-d.mean())/d.std()
dx=np.roll(d,-1,1)-np.roll(d,1,1);dy=np.roll(d,-1,0)-np.roll(d,1,0)
det=np.dstack([np.clip(.5+dx*.35,0,1),np.clip(.5+dy*.35,0,1),np.clip(.5+d*.16,0,1)])
Image.fromarray((det*255).astype(np.uint8)).save(f'{OUT}/detail.png');out.resize((640,640)).save(f'{OUT}/ground_preview.png');print('Gelände',out.size,len(trees),'Bäume')
