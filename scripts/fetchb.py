import sys,os,json,urllib.request,concurrent.futures as c
out=sys.argv[1]
B='https://assets.cms.plateau.reearth.io/assets/'
sets={'nagahama':B+'a0/415131-c741-470f-b1fb-132fd4678ca8/25203_nagahama-shi_pref_2024_citygml_1_op_bldg_3dtiles_lod1/',
'hachiman':B+'a1/26c9ad-d4f6-4272-bc23-7f70d4e5ddb7/25204_oumihachiman-shi_city_2025_citygml_1_op_bldg_3dtiles_lod1/'}
jobs=[]
for n,b in sets.items():
    os.makedirs(f'{out}/{n}',exist_ok=True)
    d=json.loads(urllib.request.urlopen(b+'tileset.json',timeout=30).read()); json.dump(d,open(f'{out}/{n}/tileset.json','w'))
    def w(t):
        if t.get('content') : jobs.append((n,b,t['content'].get('uri') or t['content'].get('url')))
        for k in t.get('children',[]): w(k)
    w(d['root']); print(n,'refine',d['root'].get('refine'),'transform' in d['root'])
def g(j):
    n,b,u=j;p=f'{out}/{n}/'+os.path.basename(u)
    if os.path.exists(p): return os.path.getsize(p)
    for k in range(3):
        try: x=urllib.request.urlopen(b+u,timeout=30).read();open(p,'wb').write(x);return len(x)
        except Exception as e: err=e
    print('FAIL',u,err);return 0
with c.ThreadPoolExecutor(8) as p: r=list(p.map(g,jobs))
print(len(r),'files',sum(r)/1e6,'MB; failed',r.count(0))
