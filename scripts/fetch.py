import sys,os,math,urllib.request,time,concurrent.futures as c
out=sys.argv[1]; W,E_,S_,N=135.80,136.45,34.93,35.56
def fx(lon,z): return int((lon+180)/360*2**z)
def fy(lat,z): return int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
jobs=[]
for l,z,ext in (('dem_png',12,'png'),('seamlessphoto',13,'jpg')):
    for x in range(fx(W,z),fx(E_,z)+1):
        for y in range(fy(N,z),fy(S_,z)+1): jobs.append((l,z,x,y,ext))
def g(j):
    l,z,x,y,e=j;p=f'{out}/{l}/{z}_{x}_{y}.{e}'
    if os.path.exists(p): return 'ok'
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(3):
        try:
            d=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}',timeout=20).read();open(p,'wb').write(d);return 'ok'
        except urllib.error.HTTPError as h:
            if h.code==404:return '404 '+l
        except Exception: time.sleep(1)
    return 'FAIL '+str(j)
from collections import Counter
with c.ThreadPoolExecutor(8) as p: print(len(jobs),Counter(p.map(g,jobs)))
