import sys,math,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
T=sys.argv[1]
def mos(l,z,ext,W,E,S,N):
    n=2**z
    fx=lambda o:(o+180)/360*n; fy=lambda a:(1-np.arcsinh(np.tan(np.radians(a)))/math.pi)/2*n
    x0,x1,y0,y1=int(fx(W)),int(fx(E)),int(fy(N)),int(fy(S))
    m=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8); miss=0
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            p=f'{T}/{l}/{z}_{x}_{y}.{ext}'
            if os.path.exists(p): m[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=np.asarray(Image.open(p).convert('RGB'))
            else: miss+=1; m[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=(128,0,0)
    return m,(lambda lo:(fx(lo)-x0)*256-.5),(lambda la:(fy(la)-y0)*256-.5),miss
def dem(m):
    v=m[...,0].astype(np.int64)*65536+m[...,1].astype(np.int64)*256+m[...,2]
    h=np.where(v<2**23,v*.01,(v-2**24)*.01); h[v==2**23]=np.nan; return h.astype(np.float32)
if __name__=='__main__':
    W,E,S,N=135.80,136.45,34.93,35.56
    m,gx,gy,ms=mos('dem_png',12,'png',W,E,S,N); h=dem(m)
    print(h.shape,'missing',ms,'nan%',np.isnan(h).mean()*100,'range',np.nanmin(h),np.nanmax(h))
    for nm,lo,la in(('湖心',136.08,35.35),('南湖',135.90,35.05),('伊吹山',136.4064,35.4178),('蓬莱山',135.886,35.205),('武奈ヶ岳',135.8967,35.2639)):
        r,c=int(round(float(gy(la)))),int(round(float(gx(lo))));w=h[r-6:r+7,c-6:c+7];print(nm,h[r,c],np.nanmax(w) if not np.isnan(w).all() else None)
    p,_,_,ms2=mos('seamlessphoto',13,'jpg',W,E,S,N);print(p.shape,'missing',ms2)
    Image.fromarray(p).resize((p.shape[1]//4,p.shape[0]//4)).save('photo_s.png')
