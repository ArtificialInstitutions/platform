# Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
# Not a build step. See the README of this prototype.
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
BOX=(11081, 2484, 11928, 3276)   # crop of the 21504-wide maps
def lon_of(x): return (x+48)/21600*360-180
def lat_of(y): return 90-(y+24)/10800*180
LON0,LON1=lon_of(BOX[0]),lon_of(BOX[2]); LAT1,LAT0=lat_of(BOX[1]),lat_of(BOX[3])   # LAT1 north
W0,H0=BOX[2]-BOX[0],BOX[3]-BOX[1]
print('bbox',LON0,LON1,LAT0,LAT1,W0,H0)
S=2; W,H=W0*S,H0*S
lev=np.load('/home/claude/demsrc/italy_raw.npy')/257.0
# metres: land ~78 m per level above 62, sea ~290 m per level below
m=np.where(lev>=62,(lev-62)*78.0,(lev-62)*290.0)
m=ndi.gaussian_filter(m,1.1)
m2=ndi.zoom(m,S,order=3)[:H,:W]
# --- masks from Natural Earth 10m
import subprocess
topo=json.load(open('/home/claude/ai3d/node_modules/world-atlas/countries-10m.json'))
def decode(topo):
    sc=topo['transform']['scale']; tr=topo['transform']['translate']; arcs=[]
    for a in topo['arcs']:
        x=y=0; pts=[]
        for dx,dy in a:
            x+=dx; y+=dy; pts.append((x*sc[0]+tr[0], y*sc[1]+tr[1]))
        arcs.append(pts)
    return arcs
ARCS=decode(topo)
def ring(idx):
    out=[]
    for i in idx:
        a=ARCS[i] if i>=0 else ARCS[~i][::-1]
        out+=a if not out else a[1:]
    return out
def polys(geom):
    if geom['type']=='Polygon': return [geom['arcs']]
    if geom['type']=='MultiPolygon': return geom['arcs']
    return []
SS=2
def px(lon,lat): return ((lon-LON0)/(LON1-LON0)*W*SS, (LAT1-lat)/(LAT1-LAT0)*H*SS)
def raster(ids=None):
    im=Image.new('L',(W*SS,H*SS),0); d=ImageDraw.Draw(im)
    for g in topo['objects']['countries']['geometries']:
        if ids is not None and g.get('id') not in ids: continue
        for poly in polys(g):
            rs=[ring(r) for r in poly]
            xs=[p[0] for p in rs[0]]; ys=[p[1] for p in rs[0]]
            if max(xs)<LON0-1 or min(xs)>LON1+1 or max(ys)<LAT0-1 or min(ys)>LAT1+1: continue
            d.polygon([px(*p) for p in rs[0]],fill=255)
            for hole in rs[1:]: d.polygon([px(*p) for p in hole],fill=0)
    return np.array(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
land=raster(); italy=raster({'380','674','336'})
land=np.clip(land,0,1); italy=np.clip(italy,0,1)
sea=land<0.5
# enforce coast: land >= 6 m, sea <= -6 m
m2=np.where(sea,np.minimum(m2,-6-ndi.distance_transform_edt(sea)*1.2),np.maximum(m2,6+np.minimum(ndi.distance_transform_edt(~sea),6)*2))
coast=np.clip(ndi.distance_transform_edt(sea)/28.0,0,1)
landd=ndi.distance_transform_edt(~sea)
# --- inland water
wat=np.array(Image.open('/home/claude/demsrc/italy_water.png'))>0
wat2=ndi.zoom(wat.astype(np.float32),S,order=1)[:H,:W]
inland=np.clip(wat2,0,1)*(landd>3)
inland=ndi.gaussian_filter(inland,0.55)
# --- detail for normals
rng=np.random.default_rng(7)
def fbm(shape,octs=5):
    out=np.zeros(shape,np.float32); amp=1; tot=0
    for o in range(octs):
        n=rng.standard_normal((shape[0]//(2**(octs-o))+2, shape[1]//(2**(octs-o))+2)).astype(np.float32)
        n=ndi.zoom(n,(shape[0]/n.shape[0], shape[1]/n.shape[1]),order=3)[:shape[0],:shape[1]]
        w=2.0**(o-octs+1); out+=n*w; tot+=w
    return out/tot
gy,gx=np.gradient(m2); slope=np.hypot(gx,gy)
ridg=1-np.abs(fbm((H,W),6))*2
mdet=m2+np.clip(slope/60,0,1)*ridg*55*(~sea)
# normal map (model space: x east, y up, z south). metres per pixel
mpp_y=(LAT1-LAT0)/H*111000; mpp_x=(LON1-LON0)/W*111000*math.cos(math.radians((LAT0+LAT1)/2))
EX=2.5*1.5
gy,gx=np.gradient(ndi.gaussian_filter(mdet,0.6))
nx=-gx/mpp_x*EX; ny=gy/mpp_y*EX   # +g = north component (rows go south)
nz=np.ones_like(nx); l=np.sqrt(nx*nx+ny*ny+nz*nz)
nm=np.stack([nx/l,ny/l,nz/l],-1)
Image.fromarray(((nm*0.5+0.5)*255).clip(0,255).astype(np.uint8)).save('dist/data/normal.png',optimize=True)
# --- albedo
day=Image.open('/home/claude/ai3d/dist/tex/day.jpg')
dx0=(LON0+180)/360*4096; dx1=(LON1+180)/360*4096; dy0=(90-LAT1)/180*2048; dy1=(90-LAT0)/180*2048
bm=np.array(day.crop((int(dx0)-2,int(dy0)-2,int(dx1)+2,int(dy1)+2)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255
def C(*c): return np.array(c,np.float32)/255
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
lat=np.linspace(LAT1,LAT0,H)[:,None]*np.ones((1,W)); 
n1=fbm((H,W),6); n2=fbm((H,W),4)
arid=ss(42.5,38.0,lat)*0.8+ss(0.2,0.5,bm[...,0]-bm[...,1]+0.25)*0.3
low=mix(C(116,150,76),C(186,162,100),arid)
crop=mix(C(164,172,88),C(206,182,112),arid)
patch=(np.floor(n1*9)%2)   # loose patchwork
plain=ss(160,40,m2)*(slope<14)
col=mix(low,mix(crop,low,patch*0.5),plain*0.8)
col=mix(col,mix(C(108,122,72),C(150,138,96),arid),ss(150,500,m2))
forest=ss(350,800,m2)*ss(1900,1400,m2)*(0.55+0.45*ss(-0.2,0.5,n2))*(1-arid*0.6)
col=mix(col,C(66,94,58),forest*0.85)
tl=(45.5-lat)*70
col=mix(col,C(132,128,104),ss(1500,2100,m2-tl))
col=mix(col,C(138,136,130),ss(2000,2600,m2-tl)*0.9)
snowline=2550+ (45.5-lat)*120
col=mix(col,C(226,231,238),ss(-150,250,m2-snowline+n2*250))
col=mix(col,bm*1.08,0.3*(1-ss(2000,2600,m2))[...,None].squeeze(-1) if False else 0.3*(1-ss(2000,2600,m2)))
# painted wash: valleys darker, ridges lighter
lap=ndi.gaussian_filter(m2,6)-m2
col=col*(1-np.clip(lap/600,-0.22,0.22))[...,None]
col=col*(1+n1[...,None]*0.07)
# beach rim, rivers, lakes
col=mix(col,C(226,208,164),ss(3.2,1.0,landd)*(~sea)*(m2<60))
col=mix(col,C(70,132,160),ss(0.5,0.85,inland))
# sea bed (seen through the resin water)
bed=mix(C(206,196,150),C(40,92,120),ss(-5,-160,m2)); bed=mix(bed,C(12,34,58),ss(-200,-2600,m2))
col=np.where(sea[...,None],bed,col)
Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).save('dist/data/albedo.jpg',quality=90)
# --- height (16 bit in R,G), masks
hq=np.clip((m2+6000)/12000*65535,0,65535).astype(np.uint16)
hp=np.zeros((H,W,3),np.uint8); hp[...,0]=hq>>8; hp[...,1]=hq&255
Image.fromarray(hp).resize((W0,H0),Image.BILINEAR) if False else None
# store height at native res (bilinear in JS)
hq0=np.clip((ndi.zoom(m2,1/S,order=1)+6000)/12000*65535,0,65535).astype(np.uint16)
hp0=np.zeros((hq0.shape[0],hq0.shape[1],3),np.uint8); hp0[...,0]=hq0>>8; hp0[...,1]=hq0&255
Image.fromarray(hp0).save('dist/data/height.png',optimize=True)
mk=np.zeros((H,W,3),np.uint8); mk[...,0]=(land*255).astype(np.uint8); mk[...,1]=(italy*255).astype(np.uint8); mk[...,2]=(coast*255).astype(np.uint8)
Image.fromarray(mk).save('dist/data/masks.png',optimize=True)
json.dump(dict(lon0=LON0,lon1=LON1,lat0=LAT0,lat1=LAT1,w=W0,h=H0),open('dist/data/meta.json','w'))
np.save('/tmp/land.npy',land); np.save('/tmp/m2.npy',m2)
print('max',m2.max(),'min',m2.min(), hq0.shape)
Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).resize((W//2,H//2)).save('/tmp/albedo_prev.png')
