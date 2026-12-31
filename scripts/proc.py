import sys,json,numpy as np
sys.path.insert(0,'.')
import base
from PIL import Image
from scipy import ndimage as nd
base.T=sys.argv[1]; WA=sys.argv[2]; part=sys.argv[3]
W,E,S,N=135.80,136.45,34.93,35.56; KX,KY=91030.,110950.; LV=84.6
MC=lambda a:(a if a.ndim==3 else a[...,None])
def rs(img,gx,gy,b,nx,ny,o=1):
    w,e,s,n=b; lo=w+(np.arange(nx)+.5)/nx*(e-w); la=n-(np.arange(ny)+.5)/ny*(n-s)
    c=np.meshgrid(gy(la),gx(lo),indexing='ij')
    if img.ndim==2: return nd.map_coordinates(img,c,order=o,mode='nearest')
    return np.stack([nd.map_coordinates(img[...,k].astype(np.float32),c,order=o,mode='nearest') for k in range(3)],-1)
def verts(img,gx,gy,b,nx,ny):  # samples exactly on the edges
    w,e,s,n=b; c=np.meshgrid(gy(np.linspace(n,s,ny)),gx(np.linspace(w,e,nx)),indexing='ij')
    return nd.map_coordinates(img,c,order=1,mode='nearest')
def lake(h):
    f=(np.abs(h-LV)<.011); f=nd.binary_opening(f,iterations=2); l,k=nd.label(f); a=np.bincount(l.ravel()); a[0]=0
    return f, l, a
def demget(z,b):
    m,gx,gy,_=base.mos('dem_png',z,'png',*b); h=base.dem(m); bad=np.isnan(h)
    if bad.any():
        i=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); h=h[tuple(i)]
    return h,gx,gy
def grade(p):
    p=np.clip(p/255,0,1)**1.0; p=p*np.array([1.10,1.02,.84]); l=p.mean(-1,keepdims=True); p=l+(p-l)*.92
    return np.clip(p**.92,0,1)
def grad(h,dx,dy):
    gy_,gx_=np.gradient(h,dy,dx); g=np.stack([gx_,gy_],-1); return np.sign(g)*np.sqrt(np.clip(np.abs(g)/2,0,1))
def save(a,p,q=88):
    Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(p,quality=q,**({'method':4} if p.endswith('webp') else {}))
def h16(h,p):
    v=np.round((np.clip(h,-200,None)+200)*20).astype(np.uint32); Image.fromarray(np.stack([v>>8,v&255,v*0],-1).astype(np.uint8)).save(p,optimize=True)
B=(W,E,S,N)
def basecolor(nx,ny):
    p,gx,gy,_=base.mos('seamlessphoto',13,'jpg',*B); return rs(p,gx,gy,B,nx,ny)
if part=='base':
    h,gx,gy=demget(12,B); f,l,a=lake(h); keep=a>300; m=keep[l]; print('lake km2',m.sum()*(31.2**2)/1e6)
    d=nd.distance_transform_edt(m)*31.; hb=np.where(m,LV-np.minimum(12,2+d*.05),h)
    H=verts(hb,gx,gy,B,1025,1211); h16(H,WA+'/h.png')
    nx,ny=2048,2420; H2=rs(h,gx,gy,B,nx,ny); g=grad(H2,(E-W)*KX/nx,(N-S)*KY/ny); save(np.dstack([g*.5+.5,g[...,:1]*0+.5]),WA+'/g.webp',92)
    ms=np.clip(rs(nd.gaussian_filter(m.astype(np.float32),.8),gx,gy,B,nx,ny),0,1); ds=rs(np.minimum(d,1500).astype(np.float32),gx,gy,B,nx,ny)/1500
    save(np.dstack([ms,ds,ds*0]),WA+'/m.png')
    np.savez('out/base.npz',h=verts(hb,gx,gy,B,2049,2421),m=ms,d=ds)
    nx,ny=4096,4840; c=basecolor(nx,ny); L=c.mean(-1); el=rs(h,gx,gy,B,nx,ny)
    snow=((L>112)&(el>230)&((c.max(-1)-c.min(-1))<60)); snow=nd.binary_opening(snow,iterations=2); 
    sm=np.clip(nd.gaussian_filter(nd.binary_dilation(snow,iterations=14).astype(np.float32),7)*1.2,0,1)
    p,x4,y4,_=base.mos('seamlessphoto',14,'jpg',*B); L4=rs(p,x4,y4,B,nx,ny).mean(-1); hp=np.clip((L4+6)/(nd.gaussian_filter(L4,9)+6),.45,1.9)
    ref=c[(el>300)&(sm<.01)]; fc=np.median(ref,0); print('snow/cloud %',sm.mean()*100,'forest',fc)
    c=c*(1-sm[...,None])+(fc*hp[...,None])*sm[...,None]
    raw=base.dem(base.mos('dem_png',12,'png',*B)[0]); sea=rs(nd.gaussian_filter((np.isnan(raw)|(raw<=0)).astype(np.float32),1),gx,gy,B,nx,ny)[...,None]; sea=np.clip(sea*2-.5,0,1); c=c*(1-sea)+np.array([14,42,70.])*sea
    save(grade(c),WA+'/c.jpg',84); Image.fromarray((grade(c)*255).astype(np.uint8)).save('out/base_c.png')
else:
    b=dict(hachiman=(136.040,136.150,35.095,35.180),nagahama=(136.232,136.298,35.402,35.448))[part]; w,e,s,n=b
    X,Y=(e-w)*KX,(n-s)*KY
    h,gx,gy=demget(14,b); f,l,a=lake(h); m=(a>3000)[l]
    d=nd.distance_transform_edt(m)*7.8; hb=np.where(m,LV-np.minimum(12,1+d*.05),h)
    vx,vy=int(X/12)+1,int(Y/12)+1; H=verts(hb,gx,gy,b,vx,vy)
    h0,x0,y0=demget(12,B); f0,l0,a0=lake(h0); m0=(a0>300)[l0]; h0=np.where(m0,LV-np.minimum(12,2+nd.distance_transform_edt(m0)*31*.05),h0)
    H0=verts(h0,x0,y0,b,vx,vy); jj,ii=np.meshgrid(np.arange(vx),np.arange(vy)); ed=np.minimum.reduce([ii,jj,vy-1-ii,vx-1-jj])*12.
    t=np.clip(ed/300,0,1); t=t*t*(3-2*t); H=H0*(1-t)+H*t; h16(H,f'{WA}/{part}_h.png')
    nx=4096 if X>8000 else 3072; ny=int(nx*Y/X); p,px,py,ms=base.mos('seamlessphoto',16,'jpg',*b); c=rs(p,px,py,b,nx,ny)
    q,qx,qy,_=base.mos('seamlessphoto',13,'jpg',*B); lo=rs(q,qx,qy,b,nx,ny); sg=110/(X/nx)
    k=8; blur=lambda a:np.stack([np.asarray(Image.fromarray(nd.gaussian_filter(a[::k,::k,i],sg/k).astype(np.float32)).resize((nx,ny),Image.BILINEAR)) for i in range(3)],-1)
    r=np.clip((blur(lo)+8)/(blur(c)+8),.4,2.2); c=c*(r*.92+.08)
    jj,ii=np.meshgrid(np.arange(nx),np.arange(ny)); ed=np.minimum.reduce([ii,jj,ny-1-ii,nx-1-jj])*(X/nx); t=np.clip(ed/350,0,1)[...,None]
    c=grade(lo*(1-t)+c*t); save(c,f'{WA}/{part}_c.jpg',82); Image.fromarray((c*255).astype(np.uint8)).save(f'out/{part}_c.png')
    g=grad(rs(h,gx,gy,b,nx//4,ny//4),X/(nx//4),Y/(ny//4)); save(np.dstack([g*.5+.5,g[...,:1]*0+.5]),f'{WA}/{part}_g.webp',90)
    mm=np.clip(rs(nd.gaussian_filter(m.astype(np.float32),1),gx,gy,b,nx//2,ny//2),0,1); dd=rs(np.minimum(d,1500).astype(np.float32),gx,gy,b,nx//2,ny//2)/1500; save(np.dstack([mm,dd,mm*0]),f'{WA}/{part}_m.png')
    # buildings
    V=np.fromfile(f'{part}_p.f64').reshape(-1,3); I=np.fromfile(f'{part}_i.u32',np.uint32).reshape(-1,3); BI=np.fromfile(f'{part}_b.u32',np.uint32)
    nb=BI.max()+1; zmin=np.full(nb,1e9);zmax=np.full(nb,-1e9); np.minimum.at(zmin,BI,V[:,2]);np.maximum.at(zmax,BI,V[:,2])
    x=(V[:,0]-w)*KX; y=(n-V[:,1])*KY
    T=V[I]; bt=BI[I[:,0]]; top=(np.abs(T[:,:,2]-zmax[bt][:,None])<.15).all(1); area=np.abs((x[I[:,1]]-x[I[:,0]])*(y[I[:,2]]-y[I[:,0]])-(x[I[:,2]]-x[I[:,0]])*(y[I[:,1]]-y[I[:,0]]))/2
    rt=I[top&(area>.01)]; rb=BI[rt[:,0]]; o=np.argsort(rb,kind='stable'); rt,rb=rt[o],rb[o]; print(part,'buildings',nb,'with roof',len(np.unique(rb)))
    hs=nd.map_coordinates(h,[gy(V[:,1]),gx(V[:,0])],order=1,mode='nearest'); gmin=np.full(nb,1e9); np.minimum.at(gmin,BI,hs)
    off=zmin-gmin; print('ellipsoid-DEM offset pct5/50/95',np.percentile(off,[5,50,95])); 
    st=np.searchsorted(rb,np.arange(nb)); en=np.searchsorted(rb,np.arange(nb),'right')
    vb,ib,hd=[],[],[]; skip=0; hts=[]
    xi=np.round(x*5).astype(np.int64); yi=np.round(y*5).astype(np.int64)
    for i in range(nb):
        t=rt[st[i]:en[i]].ravel()
        if not len(t): skip+=1; continue
        xx,yy=xi[t],yi[t]
        if xx.min()<0 or yy.min()<0 or xx.max()>X*5 or yy.max()>Y*5: skip+=1; continue
        u,inv=np.unique(xx*100000+yy,return_inverse=True)
        ux,uy=u//100000,u%100000; tr=inv.reshape(-1,3); tr=tr[(tr[:,0]!=tr[:,1])&(tr[:,1]!=tr[:,2])&(tr[:,0]!=tr[:,2])]
        s2=(ux[tr[:,1]]-ux[tr[:,0]])*(uy[tr[:,2]]-uy[tr[:,0]])-(ux[tr[:,2]]-ux[tr[:,0]])*(uy[tr[:,1]]-uy[tr[:,0]]); tr=np.where(s2[:,None]<0,tr[:,[0,2,1]],tr)
        if not len(tr) or len(u)>65535: skip+=1; continue
        ht=zmax[i]-zmin[i]; hts.append(ht); vb.append(np.stack([ux,uy],1)); ib.append(tr); hd.append((len(u),len(tr),round((gmin[i]+200)*20),round(ht*20)))
    hd=np.array(hd,np.uint16); vb=np.concatenate(vb).astype(np.uint16); ib=np.concatenate(ib).astype(np.uint16)
    open(f'{WA}/{part}_b.bin','wb').write(np.array([len(hd),len(vb),len(ib)],np.uint32).tobytes()+hd.tobytes()+vb.tobytes()+ib.tobytes())
    print('kept',len(hd),'skipped(outside view area/no roof)',skip,'height med/max',np.median(hts),max(hts),'roof tris',len(ib),'verts',len(vb))
    np.savez(f'out/{part}.npz',H=H,hd=hd,vb=vb,ib=ib,m=mm,d=dd,X=X,Y=Y)
    json.dump(dict(w=w,e=e,s=s,n=n,vx=vx,vy=vy,X=X,Y=Y),open(f'{WA}/{part}.json','w'))
