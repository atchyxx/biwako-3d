import sys,os,math,urllib.request,urllib.error,time,concurrent.futures as c
from collections import Counter
out=sys.argv[1]
def fx(lon,z): return int((lon+180)/360*2**z)
def fy(lat,z): return int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
A=[(136.040,136.150,35.095,35.180),(136.225,136.300,35.395,35.450)]
jobs=set()
for w,e,s,n in A:
    for l,z,x_ in(('dem_png',14,'png'),('seamlessphoto',16,'jpg')):
        for x in range(fx(w,z),fx(e,z)+1):
            for y in range(fy(n,z),fy(s,z)+1): jobs.add((l,z,x,y,x_))
def g(j):
    l,z,x,y,e=j;p=f'{out}/{l}/{z}_{x}_{y}.{e}'
    if os.path.exists(p): return 'ok'
    for k in range(3):
        try: d=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}',timeout=20).read();open(p,'wb').write(d);return 'ok'
        except urllib.error.HTTPError as h:
            if h.code==404:return '404 '+l
        except Exception: time.sleep(1)
    return 'FAIL'
with c.ThreadPoolExecutor(8) as p: print(len(jobs),Counter(p.map(g,sorted(jobs))))
