import * as THREE from 'three';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';
const A=window.ASSETS, $=q=>document.querySelector(q);
const W=135.80,E=136.45,S=34.93,N=35.56,KX=91.030,KY=110.950,LV=.0846,CX=(W+E)/2,CY=(S+N)/2;
const X=lo=>(lo-CX)*KX, Z=la=>-(la-CY)*KY;                       // 1単位=1km、+X東、+Z南
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
let R;try{R=new THREE.WebGLRenderer({canvas:$('#c'),antialias:true,logarithmicDepthBuffer:true})}catch(e){$('#load').textContent='この端末では3D表示（WebGL）を使えません。';throw e}
R.setPixelRatio(Math.min(devicePixelRatio,2));R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.0;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
const sc=new THREE.Scene(),cam=new THREE.PerspectiveCamera(38,1,.02,900);
const HZ=new THREE.Color(),TOP=new THREE.Color();sc.fog=new THREE.FogExp2(0xffffff,.006);
const ct=new OrbitControls(cam,R.domElement);ct.enableDamping=!reduce;ct.dampingFactor=.07;ct.maxPolarAngle=1.52;ct.minDistance=.35;ct.maxDistance=190;ct.zoomToCursor=true;
const root=new THREE.Group();sc.add(root);const U={ex:{value:1.8},time:{value:0},sun:{value:new THREE.Vector3(0,1,0)},hz:{value:HZ},top:{value:TOP},nt:{value:0},sc:{value:new THREE.Color(1,.86,.66)}};
const img=s=>new Promise((o,x)=>{const i=new Image;i.onload=()=>o(i);i.onerror=()=>x(new Error('画像を読み込めません'));i.src=s});
async function tex(s,srgb){const t=new THREE.Texture(await img(s));t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.anisotropy=srgb?R.capabilities.getMaxAnisotropy():4;t.needsUpdate=true;return t}
async function height(s){const i=await img(s),c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d',{willReadFrequently:true,colorSpace:'srgb'});g.drawImage(i,0,0);const d=g.getImageData(0,0,c.width,c.height).data,h=new Float32Array(c.width*c.height);for(let k=0;k<h.length;k++)h[k]=((d[4*k]*256+d[4*k+1])/20-200)/1000;return{h,nx:c.width,ny:c.height}}
const PB={hachiman:[136.040,136.150,35.095,35.180],nagahama:[136.232,136.298,35.402,35.448]},holes=Object.values(PB),BB=[W,E,S,N];
function grid(b,{h,nx,ny},hole){const p=new Float32Array(nx*ny*3),uv=new Float32Array(nx*ny*2),ix=[];const lo=i=>b[0]+(b[1]-b[0])*i/(nx-1),la=j=>b[3]-(b[3]-b[2])*j/(ny-1);
 for(let j=0,k=0;j<ny;j++)for(let i=0;i<nx;i++,k++){p[3*k]=X(lo(i));p[3*k+1]=h[k];p[3*k+2]=Z(la(j));uv[2*k]=i/(nx-1);uv[2*k+1]=1-j/(ny-1)}
 const I=new Uint32Array((nx-1)*(ny-1)*6);let n=0;for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){if(hole){const x=lo(i+.5),y=la(j+.5);if(holes.some(q=>x>q[0]+.0007&&x<q[1]-.0007&&y>q[2]+.0006&&y<q[3]-.0006))continue}const a=j*nx+i;I[n++]=a;I[n++]=a+nx;I[n++]=a+1;I[n++]=a+1;I[n++]=a+nx;I[n++]=a+nx+1}
 const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(new THREE.BufferAttribute(I.slice(0,n),1));g.computeBoundingSphere();return g}
function terrainMat(map,gr,nl,nb=nl,b=BB){const xf=new THREE.Vector4((b[0]-W)/(E-W),(b[2]-S)/(N-S),(b[1]-b[0])/(E-W),(b[3]-b[2])/(N-S));const m=new THREE.MeshLambertMaterial({map});m.onBeforeCompile=s=>{s.uniforms.gr={value:gr};s.uniforms.nl={value:nl};s.uniforms.nb={value:nb};s.uniforms.xf={value:xf};s.uniforms.nt=U.nt;s.uniforms.ex=U.ex;
 s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);');
 s.fragmentShader='uniform sampler2D gr,nl,nb;uniform vec4 xf;uniform float ex,nt;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','if(nt>.001){float dv=length(vViewPosition),fa=smoothstep(8.,60.,dv);vec3 l=mix(texture2D(nl,vMapUv).rgb,texture2D(nb,xf.xy+vMapUv*xf.zw).rgb,smoothstep(12.,26.,dv));vec3 lc=mix(vec3(1.,.47,.13),vec3(1.,.80,.56),smoothstep(.42,.95,l.b));totalEmissiveRadiance+=nt*(lc*(l.r*mix(1.7,.42,fa)+l.r*l.r*mix(7.,1.0,fa))+vec3(1.,.42,.13)*l.g*l.g*mix(.07,.12,fa));}').replace('#include <normal_fragment_maps>','vec2 q=texture2D(gr,vMapUv).rg*2.-1.;q=sign(q)*q*q*2.;'+'normal=normalize((viewMatrix*vec4(-q.x*ex,1.,-q.y*ex,0.)).xyz);')};return m}
function waterMat(mask,nl){return new THREE.ShaderMaterial({uniforms:{...U,mask:{value:mask},nl:{value:nl},sz:{value:new THREE.Vector2(X(E)-X(W),Z(S)-Z(N))},fd:{value:0}},vertexShader:`#include <common>
#include <logdepthbuf_pars_vertex>
varying vec2 u;varying vec3 w;void main(){u=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;
#include <logdepthbuf_vertex>
}`,fragmentShader:`#include <common>
#include <logdepthbuf_pars_fragment>
uniform sampler2D mask,nl;uniform vec3 sun,hz,top,sc;uniform vec2 sz;uniform float time,fd,nt;varying vec2 u;varying vec3 w;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float wv(vec2 p,float f){return n(p*f+time*.35)+n(p*f*1.9-time*.45)*.55;}
void main(){
#include <logdepthbuf_fragment>
vec4 m=texture2D(mask,u);if(m.r<.5)discard;vec3 V=cameraPosition-w;float d=length(V);V/=d;
float f=clamp(150./d,3.,160.),e=.35/f,am=mix(.10,.035,smoothstep(2.,40.,d)),a=wv(w.xz,f);vec2 g=vec2(wv(w.xz+vec2(e,0),f)-a,wv(w.xz+vec2(0,e),f)-a);vec3 N=normalize(vec3(-g.x*am,1.,-g.y*am));
float F=.02+.98*pow(1.-max(dot(N,V),0.),5.);vec3 r=reflect(-V,N);vec3 sky=mix(hz,top,smoothstep(0.,.55,r.y));
vec3 c=mix(vec3(.012,.075,.092),vec3(.004,.034,.068),smoothstep(0.,.3,m.g))*(.35+.9*max(sun.y,0.));
c=mix(c,sky,min(F,.75));float s=pow(max(dot(normalize(V+sun),N),0.),420.);c=c*mix(1.,.8,nt)+vec3(.003,.011,.026)*nt;s=mix(s,pow(max(dot(normalize(V+sun),N),0.),150.),nt);c+=sc*s*mix(1.6,.55,nt)*smoothstep(-.02,.1,sun.y);
if(nt>.001){vec2 dir=normalize(w.xz-cameraPosition.xz+1e-5);float re=clamp(.55*length(w.xz-cameraPosition.xz)/max(cameraPosition.y,.05),.25,5.);vec3 q=vec3(0.);float ws=0.;
for(int i=0;i<14;i++){float k=(float(i)+.35+.5*h(floor(w.xz*400.)))/14.;vec2 o=dir*k*re+vec2(-dir.y,dir.x)*(N.x+N.z)*k*re*.5;vec3 l=texture2D(nl,u+vec2(o.x,-o.y)/sz,1.5).rgb;float g=exp(-2.6*k);q+=g*mix(vec3(1.,.50,.16),vec3(1.,.80,.56),smoothstep(.4,.85,l.b))*(l.r*2.4+l.g*l.g*.9);ws+=g;}
c+=nt*q/ws*(.75+1.2*F)*(.75+.5*n(w.xz*f*.6+time*.3));}
c=mix(c,hz,1.-exp(-fd*fd*d*d));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`})}
function buildings(buf,b,map,nl){const dv=new Uint32Array(buf,0,3),[nb,nv,nt]=dv,hd=new Uint16Array(buf,12,nb*4),vb=new Uint16Array(buf,12+nb*8,nv*2),ib=new Uint16Array(buf,12+nb*8+nv*4,nt*3);
 const wx=(b[1]-b[0])*KX,wz=(b[3]-b[2])*KY,x0=X(b[0]),z0=Z(b[3]);const cap=(nt*3+nv*12)*3;let P=new Float32Array(cap),C=new Uint8Array(cap),NN=new Int8Array(cap),UV=new Float32Array(cap/3*2),o=0;
 const put=(x,y,z,n0,n1,n2,c0,c1,c2,wall)=>{if(o*3+3>P.length){const g=(A,T)=>{const q=new T(A.length*2);q.set(A);return q};P=g(P,Float32Array);C=g(C,Uint8Array);NN=g(NN,Int8Array);UV=g(UV,Float32Array)}P[3*o]=x0+x;P[3*o+1]=y;P[3*o+2]=z0+z;NN[3*o]=n0*127;NN[3*o+1]=n1*127;NN[3*o+2]=n2*127;C[3*o]=c0;C[3*o+1]=c1;C[3*o+2]=c2;UV[2*o]=wall?-1:x/wx;UV[2*o+1]=wall?-1:1-z/wz;o++};
 let v=0,t=0;for(let i=0;i<nb;i++){const nV=hd[4*i],nT=hd[4*i+1],g=(hd[4*i+2]/20-200)/1000,top=g+hd[4*i+3]/20000,bot=g-.0015,ed=new Set,x=k=>vb[2*(v+k)]/5000,z=k=>vb[2*(v+k)+1]/5000;const r=((i*7919)%997)/997,c0=105+r*105,c1=c0*(.93+.04*r),c2=c0*(.84+.1*r);
  for(let k=0;k<nT;k++){const a=ib[3*(t+k)],q=ib[3*(t+k)+1],s=ib[3*(t+k)+2];for(const j of[a,s,q])put(x(j),top,z(j),0,1,0,255,255,255,0);ed.add(a*65536+q);ed.add(q*65536+s);ed.add(s*65536+a)}
  for(const e of ed){const a=Math.floor(e/65536),q=e%65536;if(ed.has(q*65536+a))continue;const ax=x(a),az=z(a),qx=x(q),qz=z(q),l=Math.hypot(qx-ax,qz-az)||1,n0=(qz-az)/l,n2=-(qx-ax)/l;
   for(const[j,y]of[[0,top],[1,top],[1,bot],[0,top],[1,bot],[0,bot]])put(j?qx:ax,y,j?qz:az,n0,0,n2,c0,c1,c2,1)}
  v+=nV;t+=nT}
 const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.BufferAttribute(P.slice(0,o*3),3));G.setAttribute('normal',new THREE.BufferAttribute(NN.slice(0,o*3),3,true));G.setAttribute('color',new THREE.BufferAttribute(C.slice(0,o*3),3,true));G.setAttribute('uv',new THREE.BufferAttribute(UV.slice(0,o*2),2));G.computeBoundingSphere();
 const m=new THREE.MeshLambertMaterial({map,vertexColors:true,side:THREE.DoubleSide});m.onBeforeCompile=s=>{s.uniforms.nt=U.nt;s.uniforms.nl={value:nl};
 s.vertexShader='varying vec3 vO,vN0;varying vec2 vG;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
vO=position;vN0=normal;vG=vec2((position.x-(${x0.toFixed(5)}))/${wx.toFixed(5)},1.-(position.z-(${z0.toFixed(5)}))/${wz.toFixed(5)});`);
 s.fragmentShader=`uniform float nt;uniform sampler2D nl;varying vec3 vO,vN0;varying vec2 vG;
float hh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}\n`+s.fragmentShader.replace('#include <emissivemap_fragment>',`if(nt>.001){float dn=.35+.65*smoothstep(.05,.7,texture2D(nl,vG).g);
if(abs(vN0.y)<.5){vec2 q=vec2(dot(vO.xz,normalize(vec2(-vN0.z,vN0.x)))/.0028,vO.y/.0029);vec2 fw=fwidth(q);vec2 c=floor(q),r=fract(q);float px=max(fw.x,fw.y);float a=hh(vec3(c,floor(vN0.x*7.+vN0.z*13.)));
float on=step(a,.30*dn+.05)*step(.22,r.x)*step(r.x,.78)*step(.30,r.y)*step(r.y,.78);float v=mix(on,(.30*dn+.05)*.27,smoothstep(.35,1.1,px));totalEmissiveRadiance+=nt*mix(vec3(1.,.62,.28),vec3(.86,.93,1.),step(.22,fract(a*37.))*0.+step(.86,fract(a*91.)))*v*3.2;}
else totalEmissiveRadiance+=nt*vec3(1.,.55,.25)*.012*dn;}`);s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','if(vMapUv.x>-.5)diffuseColor.rgb*=texture2D(map,vMapUv).rgb*1.12;')
  .replace('#include <normal_fragment_begin>','vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')};
 const M=new THREE.Mesh(G,m);M.castShadow=M.receiveShadow=true;M.userData.count=nb;return M}
// 空
const sky=new THREE.Mesh(new THREE.SphereGeometry(600,32,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,depthTest:false,uniforms:U,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform vec3 hz,top,sun;uniform float nt;varying vec3 d;
float hs(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
void main(){vec3 v=normalize(d);vec3 c=mix(hz,top,smoothstep(0.,.38,v.y));float s=max(dot(v,sun),0.);c+=(1.-nt)*vec3(1.,.7,.4)*(pow(s,8.)*.12+pow(s,900.)*4.);
if(nt>.001){vec3 p=v*170.,i=floor(p);float a=hs(i);vec3 o=fract(p)-.5-.5*(vec3(hs(i+7.),hs(i+13.),hs(i+29.))-.5);float st=step(.92,a)*smoothstep(.26,.0,length(o))*(.4+2.4*pow(fract(a*521.),4.));c+=nt*st*smoothstep(.0,.25,v.y)*mix(vec3(1.,.86,.7),vec3(.75,.86,1.),fract(a*77.));
c+=nt*(vec3(.95,.93,.85)*2.2*smoothstep(.99990,.99994,s)+vec3(.35,.45,.65)*(pow(s,700.)*.25+pow(s,40.)*.05));}gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));sky.renderOrder=-1;sky.frustumCulled=false;sc.add(sky);
const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sc.add(sun,sun.target);const hemi=new THREE.HemisphereLight(0xbcd4ff,0x5a5140,1);sc.add(hemi);
let hour=9,moved=true;
function setSun(){const t=(hour-12)/6.6,el=Math.cos(t*Math.PI/2)*58,az=180+t*95;const a=az*Math.PI/180,e=Math.max(el,2)*Math.PI/180;U.sun.value.set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));const ss=(p,q,x)=>{x=Math.min(1,Math.max(0,(x-p)/(q-p)));return x*x*(3-2*x)},nt=ss(3,-9,el);U.nt.value=nt;
 const k=Math.min(1,Math.max(0,el/28)),L=(q,w)=>new THREE.Color(q).lerp(new THREE.Color(w),k);sun.color.copy(L('#ff9a55','#fff1dc'));sun.intensity=1.7+2.3*k;hemi.intensity=.55+.55*k;HZ.copy(L('#d9a184','#a9c6e2'));TOP.copy(L('#40587f','#1d5cab'));
 U.sc.value.setRGB(1,.86,.66);if(nt>0){HZ.lerp(new THREE.Color('#14233f'),nt);TOP.lerp(new THREE.Color('#050c1e'),nt);sun.intensity*=ss(-3,4,el);hemi.intensity*=1-.42*nt;hemi.color.set('#bcd4ff').lerp(new THREE.Color('#5f82c4'),nt);
  if(el<-3){const mh=(hour<12?hour+24:hour)-24,ma=(318+mh*6)*Math.PI/180,me=(20-mh*.8)*Math.PI/180;U.sun.value.set(Math.sin(ma)*Math.cos(me),Math.sin(me),-Math.cos(ma)*Math.cos(me));sun.color.set('#a9c1ff');sun.intensity=1.15*ss(-3,-10,el);U.sc.value.setRGB(.62,.72,.95)}}
 else hemi.color.set('#bcd4ff');
 document.body.classList.toggle('night',nt>.5);$('#day').setAttribute('aria-pressed',nt<=.5);$('#ngt').setAttribute('aria-pressed',nt>.5);sc.fog.color.copy(HZ);moved=true}
function shadow(){const d=cam.position.distanceTo(ct.target),r=Math.min(48,Math.max(1.6,d*.75)),c=ct.target;sun.target.position.copy(c);sun.position.copy(c).addScaledVector(U.sun.value,120);const s=sun.shadow.camera;s.left=s.bottom=-r;s.right=s.top=r;s.near=1;s.far=240;s.updateProjectionMatrix();sun.shadow.normalBias=r/4096*2.2;sun.shadow.bias=-.00012;R.shadowMap.needsUpdate=true}
// 地名
const PL=[['伊吹山','1,377m',136.4064,35.4178,1.377,1],['武奈ヶ岳','1,214m',135.8967,35.2639,1.214,1],['蓬莱山','1,174m',135.8861,35.2050,1.174,1],['比叡山','848m',135.8342,35.0658,.848,1],['竹生島','',136.1436,35.4231,.19,0],['沖島','',136.0636,35.2083,.2,0],['多景島','',136.1781,35.2966,.1,0],['琵琶湖大橋','',135.9333,35.1222,.1,0],['大津','',135.8686,35.0045,.1,0],['彦根','',136.2519,35.2764,.14,0],['長浜','',136.2650,35.3790,.1,0],['高島','',136.0110,35.3530,.1,0],['近江八幡','',136.0983,35.1330,.1,0],['八幡山','',136.0880,35.1450,.28,2],['西の湖','',136.1240,35.1580,.09,2],['虎姫周辺','',136.2620,35.4170,.11,2]];
const labels=PL.map(([a,b,lo,la,h,k])=>{const e=document.createElement('div');e.className='lb'+(k===1?' pk':'');e.innerHTML=`<b>${a}</b>${b?`<i>${b}</i>`:''}`;$('#labels').append(e);return{e,k,p:new THREE.Vector3(X(lo),h+.02,Z(la))}});
const v3=new THREE.Vector3;function drawLabels(){const on=$('#lab').checked,w=innerWidth,h=innerHeight,used=[];for(const l of labels){v3.copy(l.p);v3.y*=U.ex.value;const d=v3.distanceTo(cam.position);v3.project(cam);let s=on&&v3.z<1&&Math.abs(v3.x)<.98&&Math.abs(v3.y)<.96&&!(l.k===2&&d>22);const x=(v3.x+1)/2*w,y=(1-v3.y)/2*h;if(s&&used.some(u=>Math.abs(u[0]-x)<74&&Math.abs(u[1]-y)<34))s=false;l.e.style.opacity=s?1:0;if(s){used.push([x,y]);l.e.style.transform=`translate(-50%,-100%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`}}}
// 視点: [カメラ lon,lat,高さkm, 注視 lon,lat,高さkm, 強調, 時刻]
const VW={all:[136.19,34.50,68,136.135,35.225,0,1.8,9],hira:[136.16,35.135,5.2,135.93,35.265,.5,1.5,9],chikubu:[136.115,35.335,3.0,136.150,35.445,.1,1.5,15.5],hachiman:[136.118,35.103,1.15,136.083,35.148,.13,1,15],nagahama:[136.292,35.4055,.95,136.262,35.425,.1,1,15]};
let fly=null;function go(k,now){const v=VW[k],s=innerWidth<innerHeight&&k==='all'?1.95:1;const T=new THREE.Vector3(X(v[3]),v[5]*v[6],Z(v[4])),P=new THREE.Vector3(X(v[0]),v[2],Z(v[1])).sub(T).multiplyScalar(s).add(T);
 document.querySelectorAll('[data-v]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===k));fly={t:now||reduce?1:0,p0:cam.position.clone(),t0:ct.target.clone(),P,T,e0:U.ex.value,e1:v[6],h0:hour,h1:U.nt.value>.5?hour:v[7]};tw=null;ct.enabled=false}
const setEx=x=>{U.ex.value=x;root.scale.y=x;$('#ex').value=x;$('#exo').textContent=x.toFixed(1)+'倍';moved=true};
const hourTxt=h=>`${Math.floor(h)}:${String(Math.round(h%1*60/15)*15%60).padStart(2,'0')}`;
const setHour=h=>{hour=h;$('#hr').value=h;$('#hro').textContent=hourTxt(h);setSun()};
let tw=null;const dayTo=h=>{if(fly){fly.h0=fly.h1=hour}tw={h0:hour,h1:h,s:null}};$('#day').onclick=()=>dayTo(9);$('#ngt').onclick=()=>dayTo(21);
$('#ex').oninput=e=>setEx(+e.target.value);$('#hr').oninput=e=>{tw=null;if(fly)fly.h1=fly.h0=+e.target.value;setHour(+e.target.value)};
document.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>go(b.dataset.v));R.domElement.addEventListener('pointerdown',()=>{if(fly){fly=null;ct.enabled=true}});ct.addEventListener('change',()=>moved=true);
const waters=[];let H0,NB;
function clampCam(){if(!H0)return;const i=Math.round((cam.position.x-X(W))/(X(E)-X(W))*(H0.nx-1)),j=Math.round((cam.position.z-Z(N))/(Z(S)-Z(N))*(H0.ny-1));if(i<0||j<0||i>=H0.nx||j>=H0.ny)return;const m=(H0.h[j*H0.nx+i]+.05)*U.ex.value;if(cam.position.y<m)cam.position.y=m}
function resize(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();moved=true}addEventListener('resize',resize);
let last=0,ls=0;function tick(t){const dt=Math.min(.05,(t-last)/1000);last=t;if(!reduce)U.time.value+=dt;
 if(fly){fly.s??=t;fly.t=fly.t>=1?1:Math.min(1,(t-fly.s)/2400);const k=fly.t,e=k<.5?4*k**3:1-(-2*k+2)**3/2;cam.position.lerpVectors(fly.p0,fly.P,e);ct.target.lerpVectors(fly.t0,fly.T,e);setEx(fly.e0+(fly.e1-fly.e0)*e);setHour(fly.h0+(fly.h1-fly.h0)*e);moved=true;if(k>=1){fly=null;ct.enabled=true;ls=0}}
 if(tw){tw.s??=t;const k=reduce?1:Math.min(1,(t-tw.s)/2200),e=k*k*(3-2*k);setHour(tw.h0+(tw.h1-tw.h0)*e);if(fly)fly.h0=fly.h1=hour;if(k>=1)tw=null}
 ct.update();clampCam();const d=cam.position.distanceTo(ct.target);sc.fog.density=d>60?.0008:.0008+.019*Math.pow(1-d/60,2);for(const w of waters)w.uniforms.fd.value=sc.fog.density;sky.position.copy(cam.position);const sb=$('#bld').checked;for(const o of root.children)if(o.name.startsWith('b_')){const v=sb&&o.geometry.boundingSphere.center.distanceTo(cam.position)<34;if(v!==o.visible){o.visible=v;moved=true}}
 if(moved&&t-ls>90){shadow();moved=false;ls=t}R.render(sc,cam);drawLabels();requestAnimationFrame(tick)}
(async()=>{const say=s=>$('#load span').textContent=s;
 const [h,c,g,m,nl]=await Promise.all([height(A['h.png']),tex(A['c.jpg'],1),tex(A['g.webp']),tex(A['m.png']),tex(A['n.webp'])]);H0=h;NB=nl;say('地形を組み立てています');
 const base=new THREE.Mesh(grid(BB,h,true),terrainMat(c,g,nl));base.castShadow=base.receiveShadow=true;root.add(base);
 const wm=waterMat(m,nl);waters.push(wm);const wg=new THREE.PlaneGeometry(X(E)-X(W),Z(S)-Z(N),1,1).rotateX(-Math.PI/2);const wa=new THREE.Mesh(wg,wm);wa.position.y=LV;root.add(wa);
 {const p=[],q=[],{nx,ny}=h,D=-2.2,sd=(f,n)=>{for(let i=0;i<n-1;i++){const[a,b]=[f(i),f(i+1)];p.push(...a,a[0],D,a[2],...b,...b,a[0],D,a[2],b[0],D,b[2])}},gx=i=>X(W+(E-W)*i/(nx-1)),gz=j=>Z(N-(N-S)*j/(ny-1));
  sd(i=>[gx(i),h.h[(ny-1)*nx+i],gz(ny-1)],nx);sd(i=>[gx(nx-1-i),h.h[nx-1-i],gz(0)],nx);sd(j=>[gx(nx-1),h.h[(ny-1-j)*nx+nx-1],gz(ny-1-j)],ny);sd(j=>[gx(0),h.h[j*nx],gz(j)],ny);
  const G=new THREE.BufferGeometry;G.setAttribute('position',new THREE.Float32BufferAttribute(p,3));G.computeVertexNormals();root.add(new THREE.Mesh(G,new THREE.MeshLambertMaterial({color:0x6b5746,side:THREE.DoubleSide})))}
 for(const k of Object.keys(PB)){say('PLATEAUの建物を建てています');await new Promise(r=>setTimeout(r));const[h,c,g,nl,buf]=await Promise.all([height(A[k+'_h.png']),tex(A[k+'_c.jpg'],1),tex(A[k+'_g.webp']),tex(A[k+'_n.webp']),fetch(A[k+'_b.bin']).then(r=>r.arrayBuffer()).catch(()=>{const s=atob(A[k+'_b.bin'].split(',')[1]),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u.buffer})]);
  const t=new THREE.Mesh(grid(PB[k],h),terrainMat(c,g,nl,NB,PB[k]));t.castShadow=t.receiveShadow=true;root.add(t);const b=buildings(buf,PB[k],c,nl);b.name='b_'+k;root.add(b)}
 $('#bld').onchange=()=>moved=true;
 if(innerWidth<=720)$('#st').open=false;resize();setEx(1.8);setHour(location.hash==='#night'?21:9);go('all',1);window.__app={R,sc,cam,ct,root,go,U};requestAnimationFrame(t=>{last=t;tick(t);$('#load').classList.add('off');setTimeout(()=>$('#load').remove(),700)})
})().catch(e=>{console.error(e);$('#load').textContent='読み込みに失敗しました：'+e.message});
