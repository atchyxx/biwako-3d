// leaf b3dm -> [per building] lon,lat,h vertices + indices
const fs=require('fs'),path=require('path'),draco=require('draco3d');
const root=process.argv[2],name=process.argv[3],out=process.argv[4];
(async()=>{const D=await draco.createDecoderModule({});
const ts=JSON.parse(fs.readFileSync(`${root}/${name}/tileset.json`));const leaf=[];
(function w(t){const k=t.children||[];if(!k.length&&t.content)leaf.push(t);k.forEach(w)})(ts.root);
const a=6378137,e2=0.00669438002290;const P=[],I=[],B=[];let nb=0,vo=0,noDraco=0;
for(const t of leaf){const d=fs.readFileSync(`${root}/${name}/`+path.basename(t.content.uri||t.content.url));
 const L=[12,16,20,24].map(o=>d.readUInt32LE(o));const ft=JSON.parse(d.subarray(28,28+L[0]).toString()||'{}');const g=d.subarray(28+L[0]+L[1]+L[2]+L[3]);
 const n=g.readUInt32LE(12),j=JSON.parse(g.subarray(20,20+n)),bin=g.subarray(20+n+8);
 const c=(j.extensions&&j.extensions.CESIUM_RTC&&j.extensions.CESIUM_RTC.center)||ft.RTC_CENTER||[0,0,0];
 for(const m of j.meshes)for(const p of m.primitives){const x=p.extensions&&p.extensions.KHR_draco_mesh_compression;if(!x){noDraco++;continue}
  const bv=j.bufferViews[x.bufferView],b=bin.subarray(bv.byteOffset||0,(bv.byteOffset||0)+bv.byteLength);
  const dec=new D.Decoder(),me=new D.Mesh();const st=dec.DecodeArrayToMesh(new Int8Array(b),b.length,me);if(!st.ok())throw st.error_msg();
  const nv=me.num_points(),nf=me.num_faces();
  const f=(id)=>{const at=dec.GetAttributeByUniqueId(me,id),q=new D.DracoFloat32Array();dec.GetAttributeFloatForAllPoints(me,at,q);const r=new Float32Array(q.size());for(let i=0;i<r.length;i++)r[i]=q.GetValue(i);D.destroy(q);return r};
  const pos=f(x.attributes.POSITION),bk=x.attributes._BATCHID??x.attributes.BATCHID,bid=f(bk);let mx=0;
  for(let i=0;i<nv;i++){ // glTF y-up -> ECEF z-up
   const X=pos[3*i]+c[0],Y=-pos[3*i+2]+c[1],Z=pos[3*i+1]+c[2];
   const r=Math.hypot(X,Y);let la=Math.atan2(Z,r*(1-e2)),N,h;for(let k=0;k<4;k++){N=a/Math.sqrt(1-e2*Math.sin(la)**2);h=r/Math.cos(la)-N;la=Math.atan2(Z,r*(1-e2*N/(N+h)))}
   P.push(Math.atan2(Y,X)*180/Math.PI,la*180/Math.PI,h);B.push(nb+bid[i]);if(bid[i]>mx)mx=bid[i]}
  const q=new D.DracoInt32Array();for(let i=0;i<nf;i++){dec.GetFaceFromMesh(me,i,q);I.push(vo+q.GetValue(0),vo+q.GetValue(1),vo+q.GetValue(2))}
  D.destroy(q);D.destroy(me);D.destroy(dec);vo+=nv;nb+=mx+1}}
fs.writeFileSync(`${out}/${name}_p.f64`,Buffer.from(new Float64Array(P).buffer));fs.writeFileSync(`${out}/${name}_i.u32`,Buffer.from(new Uint32Array(I).buffer));fs.writeFileSync(`${out}/${name}_b.u32`,Buffer.from(new Uint32Array(B).buffer));
const s=[[1e9,-1e9],[1e9,-1e9],[1e9,-1e9]];for(let i=0;i<P.length;i++){const z=s[i%3];if(P[i]<z[0])z[0]=P[i];if(P[i]>z[1])z[1]=P[i]}
console.log(name,'leaf',leaf.length,'buildings',nb,'verts',vo,'tris',I.length/3,'nonDraco',noDraco,JSON.stringify(s))})().catch(e=>{console.error(e);process.exit(1)});
