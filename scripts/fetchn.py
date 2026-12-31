import sys,os,math,urllib.request,concurrent.futures as c
from collections import Counter
out=sys.argv[1]
def fx(lon,z): return int((lon+180)/360*2**z)
def fy(lat,z): return int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
def rng(z,w=135.80,e=136.45,s=34.93,n=35.56): return [(z,x,y) for x in range(fx(w,z),fx(e,z)+1) for y in range(fy(n,z),fy(s,z)+1)]
jobs=[('pale','https://cyberjapandata.gsi.go.jp/xyz/pale/%d/%d/%d.png'%t,t) for t in rng(14)]
jobs+=[('viirs','https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/%d/%d/%d.png'%(z,y,x),(z,x,y)) for z,x,y in rng(8)]
def g(j):
    l,u,(z,x,y)=j;p=f'{out}/{l}/{z}_{x}_{y}.png'
    if os.path.exists(p): return l+' ok'
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(3):
        try: d=urllib.request.urlopen(u,timeout=20).read();open(p,'wb').write(d);return l+' ok'
        except Exception as e: r=l+' '+str(e)[:40]
    return r
with c.ThreadPoolExecutor(8) as p: print(len(jobs),Counter(p.map(g,jobs)))
