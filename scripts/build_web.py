import sys,base64,json,os
a,app,page,out=sys.argv[1:]; M={'png':'image/png','jpg':'image/jpeg','webp':'image/webp','bin':'application/octet-stream'}
d={f:f"data:{M[f.split('.')[-1]]};base64,"+base64.b64encode(open(f'{a}/{f}','rb').read()).decode() for f in sorted(os.listdir(a)) if f.split('.')[-1] in M and f!='.DS_Store' and not f.endswith('_m.png')}
t=open(page).read(); js=open(app).read().replace('</script','<\\/script'); h=t.replace('/*ASSETS*/','window.ASSETS='+json.dumps(d)).replace('/*APP*/',js); open(out,'w').write(h); print(len(h)/1e6,'MB',len(d),'assets')
