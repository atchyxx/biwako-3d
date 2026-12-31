# 街の灯り: NASA Black Marble 2016 の明るさ × 地理院地図(淡色)の道路・家並みの位置。1点ずつの位置は推定
import sys;sys.path.insert(0,'.')
import numpy as np, base
from PIL import Image
from scipy import ndimage as nd
base.T,WA=sys.argv[1:3]; B=(135.80,136.45,34.93,35.56); W,E,S,N=B; KX,KY=91030.,110950.; rg=np.random.default_rng(7)
v,vx,vy,_=base.mos('viirs',8,'png',*B); v=np.clip((v.astype(np.float32).mean(-1)-14)/241,0,1)
p,px,py,_=base.mos('pale',14,'png',*B); p=p.astype(np.int16); sat=p.max(-1)-p.min(-1); L=p.mean(-1)
road=(sat<14)&(L>120)&(L<232)
dens=nd.uniform_filter(road.astype(np.float32),13)              # 約100m四方の道路・家並みの密度
del p
nx,ny=2400,2836; lo=W+(np.arange(nx)+.5)/nx*(E-W); la=N-(np.arange(ny)+.5)/ny*(N-S)
yy,xx=np.nonzero(road&(dens>.10))
n14=2**14; import math
fx0=int((W+180)/360*n14); fy0=int((1-math.asinh(math.tan(math.radians(N)))/math.pi)/2*n14)
jx=xx+rg.random(len(xx))-.5; jy=yy+rg.random(len(xx))-.5
lon=(jx+.5)/256+fx0; lon=lon/n14*360-180; lat=np.degrees(np.arctan(np.sinh(math.pi*(1-2*((jy+.5)/256+fy0)/n14))))
br=nd.map_coordinates(v,[vy(lat),vx(lon)],order=1,mode='nearest')
m=np.load('out/base.npz'); mk=m['m']; wy=np.clip(((N-lat)/(N-S)*mk.shape[0]).astype(int),0,mk.shape[0]-1); wx=np.clip(((lon-W)/(E-W)*mk.shape[1]).astype(int),0,mk.shape[1]-1); land=mk[wy,wx]<.35
pr=(.003+.18*br**.9)*np.clip(dens[yy,xx]*2.6,.2,1.25)
pr*=np.maximum(np.clip((br-.015)/.05,0,1),np.clip((dens[yy,xx]-.32)/.1,0,1)*.5)   # 山中の等高線や注記を拾わない
k=(rg.random(len(xx))<pr)&land; lon,lat,br=lon[k],lat[k],br[k]; amp=(.35+.65*rg.random(len(lon))**2)*(.55+.45*br); warm=rg.random(len(lon)); print('lights',len(lon))
def splat(b,nx,ny,sig,gain):
    w,e,s,n=b; x=((lon-w)/(e-w)*nx).astype(int); y=((n-lat)/(n-s)*ny).astype(int); o=(x>=0)&(x<nx)&(y>=0)&(y<ny)
    a=np.zeros((ny,nx),np.float32); c=a.copy(); np.add.at(a,(y[o],x[o]),amp[o]); np.add.at(c,(y[o],x[o]),amp[o]*warm[o])
    sp=nd.gaussian_filter(a,sig); cc=nd.gaussian_filter(c,sig*2.2)/(nd.gaussian_filter(a,sig*2.2)+1e-4)
    px_=(e-w)*KX/nx; gl=nd.gaussian_filter(a,110/px_)*(px_ and (110/px_)**2)*.09*(1 if True else 0)
    gl=gl*(100/110)**0; return np.dstack([np.clip(sp*gain,0,1),np.clip(gl/1.0,0,1)**.7,np.clip(cc,0,1)])
def save(a,f,q): Image.fromarray((a*255+.5).astype(np.uint8)).save(f,quality=q,method=4)
o=splat(B,nx,ny,.62,2.0); save(o,WA+'/n.webp',80); print('glow max/mean',o[...,1].max(),o[...,1].mean())
for nme,b in dict(hachiman=(136.040,136.150,35.095,35.180),nagahama=(136.232,136.298,35.402,35.448)).items():
    X,Y=(b[1]-b[0])*KX,(b[3]-b[2])*KY; q=2048 if X>8000 else 1536; save(splat(b,q,int(q*Y/X),.75,2.4),f'{WA}/{nme}_n.webp',80)
Image.fromarray((o[...,0]*255).astype(np.uint8)).resize((800,945),Image.BOX).save('out/n_a.png')
