from pathlib import Path
import json,hashlib
p=Path('site');f=p/'game.js';s=f.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
code="""// Optional magnetic construction guides; no persisted state or geometry changes until placement.
let r74On=true,r74Center=null,r74Pick=false,r74Guide=null,r74Free=false;
const r74Floor=id=>['soil','cobble','plaza','marble','rail'].includes(infraSpecs[id]?.type);
const r74Pt=(x,z)=>({x,z});
function r74Clear(){if(r74Guide){scene.remove(r74Guide);r74Guide.traverse(o=>{o.geometry?.dispose();o.material?.dispose()});r74Guide=null}}
function r74Draw(lines,point){r74Clear();if(!r74On||r74Free||!edActive)return;r74Guide=new T.Group();r74Guide.renderOrder=1000;scene.add(r74Guide);
 for(let [a,b] of lines){let vertices=[];let n=Math.max(1,Math.min(100,Math.ceil(Math.hypot(b.x-a.x,b.z-a.z)/2)));for(let i=0;i<=n;i++){let t=i/n,x=a.x+(b.x-a.x)*t,z=a.z+(b.z-a.z)*t;vertices.push(x,surface(x,z)+.30,z)}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));let m=new T.LineBasicMaterial({color:0x48e6ff,depthTest:false,transparent:true,opacity:.9});let line=new T.Line(g,m);line.renderOrder=1001;r74Guide.add(line)}
 if(point){let g=new T.RingGeometry(.65,.93,32);g.rotateX(-Math.PI/2);let m=new T.MeshBasicMaterial({color:0xffd16a,side:T.DoubleSide,depthTest:false});let o=new T.Mesh(g,m);o.position.set(point.x,surface(point.x,point.z)+.38,point.z);o.renderOrder=1002;r74Guide.add(o)}
}
function r74CenterOf(r){let x=r.x,z=r.z,rad=0;try{let b=edSelectionBounds(r);if(b&&!b.isEmpty()){x=(b.min.x+b.max.x)/2;z=(b.min.z+b.max.z)/2;rad=Math.max(0,Math.min(b.max.x-b.min.x,b.max.z-b.min.z)/2)}}catch{}return{x,z,rot:r.rot||0,radius:rad,id:r.id}}
function r74SetCenter(c){r74Center=c;r74Pick=false;$('r74Center').classList.toggle('on',!!c);$('r74Center').textContent=c?'CENTRO FIJO':'FIJAR CENTRO';if(c){edStatus('Centro fijado · guías diagonales y simetría');r74Draw(r74Axes(c),c)}else r74Clear()}
function r74Axes(c){let lines=[];for(let i=0;i<4;i++){let a=-(c.rot||0)+i*Math.PI/4,dx=Math.cos(a)*45,dz=Math.sin(a)*45;lines.push([r74Pt(c.x-dx,c.z-dz),r74Pt(c.x+dx,c.z+dz)])}return lines}
function r74Nearest(p,id,rot,scale=1,exclude=null){if(!r74On||r74Free||!r74Floor(id))return{...p,rot};let spec=infraSpecs[id],best=null;const offer=(x,z,r,lines)=>{let d=Math.hypot(p.x-x,p.z-z);if(d<=Math.min(2.3,Math.max(.85,spec.w*.45))&&(!best||d<best.d))best={x,z,rot:r||0,d,lines}};
 for(let r of edRecords.values()){if(r.deleted||r.id===exclude||r.kind!=='infra'||!r74Floor(r.name))continue;let v=infraSpecs[r.name];if(v.type!==spec.type||Math.hypot(p.x-r.x,p.z-r.z)>Math.max(v.l,v.w)*r.scale+Math.max(spec.l,spec.w)*scale+4)continue;
 let co=Math.cos(r.rot),si=Math.sin(r.rot);for(let [dx,dz] of [[(v.l*r.scale+spec.l*scale)/2,0],[-(v.l*r.scale+spec.l*scale)/2,0],[0,(v.w*r.scale+spec.w*scale)/2],[0,-(v.w*r.scale+spec.w*scale)/2]]){let x=r.x+dx*co+dz*si,z=r.z-dx*si+dz*co;offer(x,z,r.rot,[[r74Pt(r.x-dx*co-dz*si,r.z+dx*si-dz*co),r74Pt(x+dx*co+dz*si,z-dx*si+dz*co)]])}
 }
 if(r74Center){let c=r74Center,dx=p.x-c.x,dz=p.z-c.z;for(let i=0;i<4;i++){let a=-c.rot+i*Math.PI/4,ux=Math.cos(a),uz=Math.sin(a),t=dx*ux+dz*uz;offer(c.x+t*ux,c.z+t*uz,rot,r74Axes(c))}}
 return best||{...p,rot};
}
function r74Drag(a,b,c){if(!r74On||r74Free||!r74Floor(c?.id))return{a,b};let v=infraSpecs[c.id],d=Math.hypot(b.x-a.x,b.z-a.z);if(d<.4||['plaza','marble'].includes(v.type))return{a,b};let start={x:a.x,z:a.z},end={x:b.x,z:b.z},lines=[],origin=r74Center,rev=false;
 // Begin from the fountain rim, not inside the fountain. Either drag direction is accepted.
 if(origin){let da=Math.hypot(a.x-origin.x,a.z-origin.z),db=Math.hypot(b.x-origin.x,b.z-origin.z),threshold=origin.radius+Math.max(2,v.w);if(db<=threshold&&da>db){start={x:b.x,z:b.z};end={x:a.x,z:a.z};rev=true;[da,db]=[db,da]}if(da<=threshold){let raw=Math.atan2(end.z-origin.z,end.x-origin.x),base=-origin.rot,angle=base+Math.round((raw-base)/(Math.PI/4))*Math.PI/4,ux=Math.cos(angle),uz=Math.sin(angle),radius=origin.radius;start=r74Pt(origin.x+radius*ux,origin.z+radius*uz);let len=Math.max(v.l,(end.x-start.x)*ux+(end.z-start.z)*uz);end=r74Pt(start.x+len*ux,start.z+len*uz);lines=r74Axes(origin);return{a:start,b:end,lines,center:origin,radial:true,rev}}}
 // Join endpoints of existing compatible runs; preserve their orientation.
 let best=null;for(let r of edRecords.values()){if(r.deleted||r.kind!=='infra'||!r74Floor(r.name))continue;let q=infraSpecs[r.name];if(q.type!==v.type)continue;for(let sign of [-1,1]){let ux=Math.cos(r.rot)*sign,uz=-Math.sin(r.rot)*sign,ex=r.x+ux*q.l*r.scale/2,ez=r.z+uz*q.l*r.scale/2,dist=Math.hypot(start.x-ex,start.z-ez),proj=(end.x-ex)*ux+(end.z-ez)*uz;if(dist<=2.3&&proj>.4&&(!best||dist<best.dist))best={ex,ez,ux,uz,proj,dist}}}if(best){let {ex,ez,ux,uz,proj}=best;start=r74Pt(ex,ez);end=r74Pt(ex+proj*ux,ez+proj*uz);return{a:start,b:end,lines:[[r74Pt(ex-20*ux,ez-20*uz),r74Pt(end.x+10*ux,end.z+10*uz)]],center:start}}
 return{a,b,lines};
}
function r74Preview(p,d){if(!p||!r74On||r74Free){r74Clear();return}let r=edRecords.get(edSelected),id=edMode==='add'?edPending?.id:r?.name;if(!r74Floor(id)){if(r74Center)r74Draw(r74Axes(r74Center),r74Center);else r74Clear();return}
 if(edMode==='add'&&d?.mode==='add'&&d.moved&&p06Start){let q=r74Drag(p06Start,p,edPending);r74Draw([...(q.lines||[]),[q.a,q.b]],q.center||q.a);r7Position(q.b);return}
 let rot=edMode==='add'?p06Yaw:r?.rot||0,q=r74Nearest(p,id,rot,edMode==='add'?1:r?.scale||1,edMode==='add'?null:r?.id);r74Draw(q.lines||[],q.lines?q:null);if(q.lines){if(edMode==='add'){r7Position(q);if(r7Preview)r7Preview.group.rotation.y=q.rot}else if(edMode==='move')r7Position(q,q.rot)}
}
function r74Bind(){ $('r74Snap').onclick=()=>{r74On=!r74On;$('r74Snap').textContent='GUÍAS: '+(r74On?'SÍ':'NO');$('r74Snap').classList.toggle('on',r74On);r74Clear()};$('r74Center').onclick=()=>{if(r74Center){r74SetCenter(null);return}let r=edRecords.get(edSelected);if(r&&!r.deleted){r74SetCenter(r74CenterOf(r));return}r74Pick=true;edSetMode('select');edStatus('Tocá una fuente o un punto del suelo para fijar centro')};addEventListener('keydown',e=>{if(e.key==='Shift'){r74Free=true;r74Clear()}if(e.key==='Escape'){r74Pick=false;r74Clear()}},true);addEventListener('keyup',e=>{if(e.key==='Shift')r74Free=false},true);addEventListener('blur',()=>{r74Free=false;r74Clear()})}
"""
rep("function infraQuick(id){",code+"\nfunction infraQuick(id){")
rep("function edBind(){sourceBind();","function edBind(){sourceBind();r74Bind();")
rep("if(edMode==='select'){let hit=edHit(e),ground=edGround(e);","if(edMode==='select'){let hit=edHit(e),ground=edGround(e);if(r74Pick&&ground){r74SetCenter(hit?r74CenterOf(hit):{x:ground.x,z:ground.z,rot:0,radius:0});edDown=null;e.preventDefault();e.stopImmediatePropagation();return}")
rep("if(pt)r7Position(pt);return}","if(pt){let q=r74Nearest(pt,r?.name,r?.rot||0,r?.scale||1,r?.id);r7Position(q,q.rot);r74Draw(q.lines||[],q.lines?q:null)}return}")
rep("if(r&&pt&&!r.deleted&&!r.locked){r.x=pt.x;r.z=pt.z;edApply(r);","if(r&&pt&&!r.deleted&&!r.locked){let q=r74Nearest(pt,r.name,r.rot,r.scale,r.id);r.x=q.x;r.z=q.z;r.rot=q.rot;edApply(r);")
rep("edUpdateSelection();r7Buttons();return}if(d.mode==='select')","r74Clear();edUpdateSelection();r7Buttons();return}if(d.mode==='select')")
rep("if(d?.mode==='rotate'&&d.moved)","r74Preview(p,d);if(d?.mode==='rotate'&&d.moved)")
rep("if(d.mode==='move'&&p){r.x=clamp(p.x","if(d.mode==='move'&&p){let q=r74Nearest(p,r.name,r.rot,r.scale,r.id);p=q;r.rot=q.rot;r.x=clamp(p.x")
rep("function edSetMode(m){r7Clear();","function edSetMode(m){r74Clear();r7Clear();")
rep("function edToggle(){r7Clear();","function edToggle(){r74Clear();r7Clear();")
rep("if(c.kind==='infra'){let chain=infraChain(a,b,c);if(chain)rows=chain;","if(c.kind==='infra'){let q=r74Drag(a,b,c),chain=infraChain(q.a,q.b,c);if(chain)rows=chain;else if(r74Floor(c.id)){let pt=r74Nearest(b,c.id,p06Yaw);rows=[{x:pt.x,z:pt.z,rot:pt.rot,offset:0}]}r74Clear();")
rep("GOLDEN R7.3 · CAMINOS ORIGINALES","GOLDEN R7.4 · GUÍAS INTELIGENTES")
rep("window.__p06={ready:true,","window.__p06={ready:true,alignment:()=>({on:r74On,center:r74Center,visible:!!r74Guide}),alignPoint:(x,z,id,rot=0)=>r74Nearest({x,z},id,rot),alignDrag:(ax,az,bx,bz,id)=>r74Drag({x:ax,z:az},{x:bx,z:bz},{id}),")
f.write_text(s)
h=p/'index.html';s=h.read_text()
rep('EDITOR DE MUNDOS · GOLDEN R7.3','EDITOR DE MUNDOS · GOLDEN R7.4')
rep('<button id="infraQuickSoil"','<button id="r74Snap" class="on" title="Mayúsculas para desactivar temporalmente">GUÍAS: SÍ</button><button id="r74Center" title="Seleccioná una fuente y fijá su centro; pulsá de nuevo para liberar">FIJAR CENTRO</button><button id="infraQuickSoil"')
h.write_text(s)
m=p/'RELEASE-MANIFEST.json';j=json.loads(m.read_text());j['release']='GOLDEN R7.4 SMART GUIDES'
for n in ['game.js','index.html']:j['files'][n]=hashlib.sha256((p/n).read_bytes()).hexdigest()
m.write_text(json.dumps(j,ensure_ascii=False,indent=2))
print('R74_GUIDES: oriented tile edges, radial 45-degree center and endpoint joining')
