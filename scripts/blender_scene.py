# 琵琶湖シーンを組む:  Blender -b --python-exit-code 1 --python blender_scene.py -- <加工データ> <web_assets> <出力フォルダ> <shot> <幅> <サンプル> [save]
import bpy,sys,math,numpy as np
from mathutils import Vector
D,WA,OUT,SHOT,WID,SPP=sys.argv[sys.argv.index('--')+1:][:6]; SAVE='save' in sys.argv; WID,SPP=int(WID),int(SPP)
W,E,S,N=135.80,136.45,34.93,35.56; KX,KY=91.030,110.950; LV=.0846
CX,CY=(W+E)/2,(S+N)/2; X=lambda lo:(lo-CX)*KX; Y=lambda la:(la-CY)*KY
EX={'overview':2.0,'hachiman':1.0,'nagahama':1.0}[SHOT]   # 高さの強調倍率
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mesh(name,co,fa,uv=None,mats=(),mi=None,smooth=True):
    me=bpy.data.meshes.new(name); k=fa.shape[1]; me.vertices.add(len(co)); me.vertices.foreach_set('co',co.astype(np.float32).ravel())
    me.loops.add(fa.size); me.loops.foreach_set('vertex_index',fa.astype(np.int32).ravel()); me.polygons.add(len(fa)); me.polygons.foreach_set('loop_start',np.arange(0,fa.size,k,dtype=np.int32))
    if mi is not None: me.polygons.foreach_set('material_index',mi.astype(np.int32))
    if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv',uv[fa.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth',np.full(len(fa),smooth)); me.update(calc_edges=True); me.validate()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    return o
def grid(b,H,hole=None):
    ny,nx=H.shape; lo=np.linspace(b[0],b[1],nx); la=np.linspace(b[3],b[2],ny); LO,LA=np.meshgrid(lo,la)
    co=np.stack([X(LO),Y(LA),H*EX],-1).reshape(-1,3); uv=np.stack([(LO-b[0])/(b[1]-b[0]),(LA-b[2])/(b[3]-b[2])],-1).reshape(-1,2)
    i=np.arange(nx*ny).reshape(ny,nx); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1)
    if hole:
        cx=(lo[1:]+lo[:-1])/2; cy=(la[1:]+la[:-1])/2; q=np.zeros(f.shape[:2],bool)
        for h in hole: q|=((cx>h[0]+.0004)&(cx<h[1]-.0004))[None]&((cy>h[2]+.0003)&(cy<h[3]-.0003))[:,None]
        return co,f[~q],uv
    return co,f.reshape(-1,4),uv
def img(p,nc=False):
    i=bpy.data.images.load(p); 
    if nc: i.colorspace_settings.name='Non-Color'
    return i
HAZE={'overview':(2500.,(.55,.68,.85)),'hachiman':(75.,(.42,.56,.78)),'nagahama':(75.,(.42,.56,.78))}[SHOT]
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return m,t,t.nodes.new,t.links.new
def finish(t,sh):
    n,l=t.nodes.new,t.links.new; o=n('ShaderNodeOutputMaterial'); c=n('ShaderNodeCameraData'); a=n('ShaderNodeMath');a.operation='DIVIDE';a.inputs[1].default_value=-HAZE[0]; l(c.outputs['View Distance'],a.inputs[0])
    e=n('ShaderNodeMath');e.operation='EXPONENT';l(a.outputs[0],e.inputs[0]); s=n('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[0].default_value=1;l(e.outputs[0],s.inputs[1])
    lp=n('ShaderNodeLightPath'); mu=n('ShaderNodeMath');mu.operation='MULTIPLY';l(s.outputs[0],mu.inputs[0]);l(lp.outputs['Is Camera Ray'],mu.inputs[1])
    em=n('ShaderNodeEmission');em.inputs[0].default_value=(*HAZE[1],1);em.inputs[1].default_value=.9; mx=n('ShaderNodeMixShader');l(mu.outputs[0],mx.inputs[0]);l(sh,mx.inputs[1]);l(em.outputs[0],mx.inputs[2]);l(mx.outputs[0],o.inputs[0])
def terrain_mat(name,p):
    m,t,n,l=mat(name); i=n('ShaderNodeTexImage');i.image=img(p);i.interpolation='Cubic'; b=n('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.12
    ga=n('ShaderNodeGamma');ga.inputs[1].default_value=1.22;l(i.outputs[0],ga.inputs[0]); mu=n('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;mu.inputs[7].default_value=(1.16,1.02,.70,1);l(ga.outputs[0],mu.inputs[6]); l(mu.outputs[2],b.inputs['Base Color']); finish(t,b.outputs[0]); return m
def water_mat(name,p):
    m,t,n,l=mat(name); i=n('ShaderNodeTexImage');i.image=img(p,True); s=n('ShaderNodeSeparateColor');l(i.outputs[0],s.inputs[0])
    r=n('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.014,.065,.080,1);r.color_ramp.elements[1].color=(.004,.022,.048,1);r.color_ramp.elements[1].position=.28;l(s.outputs[1],r.inputs[0])
    b=n('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.16;b.inputs['IOR'].default_value=1.333;l(r.outputs[0],b.inputs['Base Color'])
    g=n('ShaderNodeNewGeometry'); z=n('ShaderNodeTexNoise');z.inputs['Scale'].default_value=18 if SHOT!='overview' else 5;z.inputs['Detail'].default_value=6;l(g.outputs['Position'],z.inputs['Vector'])
    u=n('ShaderNodeBump');u.inputs['Strength'].default_value=.25;u.inputs['Distance'].default_value=.004 if SHOT!='overview' else .012;l(z.outputs[0],u.inputs['Height']);l(u.outputs[0],b.inputs['Normal'])
    k=n('ShaderNodeMath');k.operation='GREATER_THAN';k.inputs[1].default_value=.5;l(s.outputs[0],k.inputs[0]); tr=n('ShaderNodeBsdfTransparent'); mx=n('ShaderNodeMixShader');l(k.outputs[0],mx.inputs[0]);l(tr.outputs[0],mx.inputs[1]);l(b.outputs[0],mx.inputs[2]); finish(t,mx.outputs[0]); return m
PB={'hachiman':(136.040,136.150,35.095,35.180),'nagahama':(136.232,136.298,35.402,35.448)}
B=(W,E,S,N); z=np.load(D+'/base.npz'); H=z['h']/1000; 
co,f,uv=grid(B,H,list(PB.values())); mesh('地形_琵琶湖全域',co,f,uv,[terrain_mat('地表_全域',WA+'/c.jpg')])
wz=np.full((2,2),LV); wx=np.full((400,372),LV); co,f,uv=grid(B,wx,None); mesh('水面_琵琶湖',co-[0,0,.0004],f,uv,[water_mat('湖水',WA+'/m.png')])
for k,b in PB.items():
    q=np.load(f'{D}/{k}.npz'); co,f,uv=grid(b,q['H']/1000); mesh('地形_'+k,co,f,uv,[terrain_mat('地表_'+k,f'{WA}/{k}_c.jpg')])
    hd,vb,ib=q['hd'].astype(np.int64),q['vb'].astype(np.float64)/5000,q['ib'].astype(np.int64); nv,nt=hd[:,0],hd[:,1]; vo=np.cumsum(nv)-nv; bv=np.repeat(np.arange(len(hd)),nv); T=ib+np.repeat(vo,nt)[:,None]
    g=(hd[:,2]/20-200)/1000; h=hd[:,3]/20000; x=X(b[0])+vb[:,0]; y=Y(b[3])-vb[:,1]; n=len(x)
    top=np.stack([x,y,(g+h)[bv]*EX],1); bot=np.stack([x,y,(g-.0015)[bv]*EX],1)
    ed=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); key=ed[:,0]*n+ed[:,1]; bd=ed[~np.isin(key,ed[:,1]*n+ed[:,0])]
    a,c=bd[:,0],bd[:,1]; wl=np.concatenate([np.stack([a,c,c+n],1),np.stack([a,c+n,a+n],1)])
    uvb=np.stack([vb[:,0]/(q['X']/1000),1-vb[:,1]/(q['Y']/1000)],1); fa=np.concatenate([T,wl])
    m,t,nn,l=mat('壁_'+k); r=nn('ShaderNodeNewGeometry'); cr=nn('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.20,.165,.13,1);cr.color_ramp.elements[1].color=(.62,.59,.54,1);l(r.outputs['Random Per Island'],cr.inputs[0]); p=nn('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.8;l(cr.outputs[0],p.inputs['Base Color']);finish(t,p.outputs[0])
    mesh('PLATEAU建物_'+k,np.concatenate([top,bot]),fa,np.concatenate([uvb,uvb]),[bpy.data.materials['地表_'+k],m],np.r_[np.zeros(len(T)),np.ones(len(wl))],False)
    print(k,'buildings',len(hd),'faces',len(fa))
# 太陽と空
sun=bpy.data.lights.new('太陽','SUN'); so=bpy.data.objects.new('太陽',sun); sc.collection.objects.link(so)
az,el={'overview':(118,32),'hachiman':(235,30),'nagahama':(235,30)}[SHOT]; a,e=math.radians(az),math.radians(el)
v=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))); so.rotation_euler=v.to_track_quat('Z','Y').to_euler(); sun.energy=5.5; sun.color=(1,.93,.82); sun.angle=.0093
w=bpy.data.worlds.new('空'); sc.world=w; w.use_nodes=True; t=w.node_tree; n,l=t.nodes.new,t.links.new; bg=t.nodes['Background'] if 'Background' in t.nodes else n('ShaderNodeBackground')
tc=n('ShaderNodeTexCoord');sp=n('ShaderNodeSeparateXYZ');l(tc.outputs['Generated'],sp.inputs[0]);cr=n('ShaderNodeValToRGB');l(sp.outputs[2],cr.inputs[0]);q=cr.color_ramp
q.elements[0].position=0;q.elements[0].color=(*[c*.9 for c in HAZE[1]],1);q.elements[1].position=.55;q.elements[1].color=(.07,.19,.50,1);x=q.elements.new(.12);x.color=(.27,.44,.72,1);l(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.55
if SHOT=='overview':
    for i in list(bg.inputs[0].links): t.links.remove(i)
    bg.inputs[0].default_value=(.72,.80,.92,1)
if SHOT=='overview':  # 模型の側面と台
    p=mat('台座の断面');m=p[0];b=p[2]('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.10,.075,.055,1);b.inputs['Roughness'].default_value=.9;finish(p[1],b.outputs[0])
    R=[H[0],H[:,-1],H[-1][::-1],H[:,0][::-1]]; lo=X(np.linspace(W,E,H.shape[1]));la=Y(np.linspace(N,S,H.shape[0])); xs=np.r_[lo,np.full(len(la),lo[-1]),lo[::-1],np.full(len(la),lo[0])];ys=np.r_[np.full(len(lo),la[0]),la,np.full(len(lo),la[-1]),la[::-1]];zz=np.concatenate(R)*EX;k=len(xs)
    co=np.concatenate([np.stack([xs,ys,zz],1),np.stack([xs,ys,zz*0-2.2],1)]);i=np.arange(k-1);mesh('台座',co,np.stack([i,i+1,i+1+k,i+k],1),None,[m],None,False)
    p=mat('背景');m=p[0];b=p[2]('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.42,.43,.44,1);b.inputs['Roughness'].default_value=.9;o=p[2]('ShaderNodeOutputMaterial');p[3](b.outputs[0],o.inputs[0]);s=900;mesh('床',np.array([[-s,-s,-2.2],[s,-s,-2.2],[s,s,-2.2],[-s,s,-2.2]]),np.array([[0,1,2,3]]),None,[m],None,False)
cam=bpy.data.cameras.new('カメラ');c=bpy.data.objects.new('カメラ',cam);sc.collection.objects.link(c);sc.camera=c;cam.clip_end=5000;cam.clip_start=.01
P,T,L=dict(overview=((9,-98,92),(0.3,-3.2,0),56),hachiman=((X(136.118),Y(35.103),1.15),(X(136.083),Y(35.148),.13),32),nagahama=((X(136.292),Y(35.4055),.95),(X(136.262),Y(35.425),.1),32))[SHOT]
c.location=P;c.rotation_euler=(Vector(T)-Vector(P)).to_track_quat('-Z','Y').to_euler();cam.lens=L
r=sc.render;r.engine='CYCLES';r.resolution_x=WID;r.resolution_y=int(WID*(9/16 if SHOT!='overview' else .78));r.filepath=f'{OUT}/{SHOT}.png'
y=sc.cycles;y.samples=SPP;y.use_denoising=True;y.max_bounces=5;y.transparent_max_bounces=8
pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices:d.use=d.type=='METAL'
y.device='GPU';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';sc.view_settings.exposure={'overview':.1}.get(SHOT,.2)
if SAVE: bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/biwako_{SHOT}.blend',compress=True)
bpy.ops.render.render(write_still=True)
