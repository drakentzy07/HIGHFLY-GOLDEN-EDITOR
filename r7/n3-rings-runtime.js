// R10 N3 dual scene adapter. All private archive bytes remain in local IndexedDB.
let n3RingZip=null,n3RingZipAPI=null,n3RingFiles=new Map(),n3RingRegistry=[],n3RingMeta=new Map(),n3RingPlan=null,n3RingModels=new Map(),n3RingReads={exterior:0,interior:0},n3RingInner=null,n3RingBusy=false,n3RingIssues=[],n3RingRoads=new Map(),n3RingOriginal=null;
const N3R_DB='highfly-n3-dual-scenes-v1';
function n3RingDB(){return new Promise((ok,no)=>{let r=indexedDB.open(N3R_DB,1);r.onupgradeneeded=()=>r.result.createObjectStore('pack');r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error)})}
async function n3RingStore(value){let db=await n3RingDB();try{return await new Promise((ok,no)=>{let t=db.transaction('pack',value?'readwrite':'readonly'),r=value?t.objectStore('pack').put(value,'v1'):t.objectStore('pack').get('v1');t.oncomplete=()=>ok(r.result);t.onerror=()=>no(t.error);t.onabort=()=>no(t.error)})}finally{db.close()}}
async function n3RingArchive(blob){
 if(!blob||blob.size>1024*1024*1024)throw Error('Paquete ausente o mayor a 1 GB');
 let api=await import('https://cdn.jsdelivr.net/npm/@zip.js/zip.js@2.8.21/+esm'),reader=new api.ZipReader(new api.BlobReader(blob),{useWebWorkers:false}),files=new Map();
 try{for(let f of await reader.getEntries()){if(f.directory)continue;if(files.has(f.filename)||!(/^(?:registry\.json|arvelia-n3-rings\.json|[a-z0-9-]+\/(?:exterior\.glb|interior\.glb|building\.json))$/.test(f.filename)))throw Error('Entrada inesperada: '+f.filename);files.set(f.filename,f)}
 let read=async n=>{let f=files.get(n);if(!f||f.uncompressedSize>2*1024*1024)throw Error('Metadatos ausentes: '+n);return JSON.parse(await f.getData(new api.TextWriter(),{checkSignature:true}))};
 let r=await read('registry.json'),plan=await read('arvelia-n3-rings.json'),meta=new Map();
 if(r.schema!=='HIGHFLY-N3-DUAL/1'||r.sourceVersion!=='R24.1'||r.count!==70||r.entries?.length!==70||plan.schema!=='HIGHFLY-N3-RINGS/1'||plan.rings?.length!==5||plan.gates?.length!==4||plan.R!==210||plan.lots?.length>500)throw Error('Catálogo o plano incompatible');
 let ids=new Set();for(let e of r.entries){if(!/^[a-z0-9-]+-b$/.test(e.id)||ids.has(e.id)||e.exterior!==e.id+'/exterior.glb'||e.meta!==e.id+'/building.json'||!files.has(e.exterior)||!e.open&&(e.interior!==e.id+'/interior.glb'||!files.has(e.interior)))throw Error('Modelo incompleto: '+e.id);ids.add(e.id);let m=await read(e.meta);if(m.id!==e.id||!m.bounds||![...m.bounds.min,...m.bounds.max].every(Number.isFinite)||!m.sha256?.exterior||(!e.open&&!m.sha256?.interior))throw Error('Ficha inválida: '+e.id);meta.set(e.id,m)}
 let lots=new Set(),used=new Set();for(let l of plan.lots){if(lots.has(l.id)||!ids.has(l.asset)||![l.x,l.z,l.rot,l.scale].every(Number.isFinite)||Math.abs(l.x)>530||Math.abs(l.z)>530||l.scale<.1||l.scale>8)throw Error('Parcela inválida '+l.id);lots.add(l.id);used.add(l.asset)}if(used.size!==70||!plan.gates.every(id=>lots.has(id)))throw Error('El plano no usa el catálogo completo');
 for(let r of [...plan.roads,...plan.access])if(!Array.isArray(r.points)||r.points.length<2||r.points.length>600||!r.points.every(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p.every(v=>Math.abs(v)<540))||!Number.isFinite(r.width)||r.width<=0||r.width>25)throw Error('Camino inválido');
 return {api,reader,files,registry:r.entries,plan,meta}
 }catch(e){await reader.close();throw e}
}
async function n3RingRead(){let b=await n3RingStore();if(!b)return;let a=await n3RingArchive(b);n3RingZip=a.reader;n3RingZipAPI=a.api;n3RingFiles=a.files;n3RingRegistry=a.registry;n3RingMeta=a.meta;n3RingPlan=a.plan}
async function n3RingGLB(id,interior=false){let m=n3RingMeta.get(id),e=n3RingRegistry.find(v=>v.id===id),name=interior?e?.interior:e?.exterior;if(!m||!name)throw Error('Escena no disponible');let f=n3RingFiles.get(name);if(!f||f.uncompressedSize>100*1024*1024)throw Error('GLB supera presupuesto');let b=await f.getData(new n3RingZipAPI.Uint8ArrayWriter(),{checkSignature:true}),v=new DataView(b.buffer,b.byteOffset,b.byteLength);if(b.length<20||v.getUint32(0,true)!==0x46546c67||v.getUint32(4,true)!==2||v.getUint32(8,true)!==b.length)throw Error('GLB inválido');
 let hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b))).map(x=>x.toString(16).padStart(2,'0')).join('');if(hash!==(interior?m.sha256.interior:m.sha256.exterior))throw Error('Integridad incorrecta: '+id);let n=v.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(b.subarray(20,20+n)).trim());for(let q of [...(j.buffers||[]),...(j.images||[])])if(q.uri&&!q.uri.startsWith('data:'))throw Error('GLB con recurso externo bloqueado');
 n3RingReads[interior?'interior':'exterior']++;return (await gl.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene
}
async function n3RingExterior(id){if(!n3RingModels.has(id))n3RingModels.set(id,n3RingGLB(id,false));let o=(await n3RingModels.get(id)).clone(true);return o}
function n3RingDoor(r){let d=r.n3Meta?.door;if(!d)return null;let c=Math.cos(r.rot),s=Math.sin(r.rot);return{x:r.x+r.scale*(d.x*c+d.z*s),z:r.z+r.scale*(-d.x*s+d.z*c),fx:-s,fz:-c}}
function n3RingEntryAccess(r){
 if(!r.n3Lot||!r.native||!r.n3Meta?.door||r.n3Lot.ring===6)return;let d=n3RingDoor(r),a=n3RingRoads.get(r.id);if(!a)return;
 if(r.n3Access){scene.remove(r.n3Access);r.n3Access.geometry.dispose()}let points=[[d.x,d.z],[d.x+d.fx*2.4,d.z+d.fz*2.4],a],pos=[],uv=[],ix=[];
 for(let k=1;k<points.length;k++){let [x,z]=points[k-1],[X,Z]=points[k],L=Math.hypot(X-x,Z-z);if(L<.05)continue;let nx=-(Z-z)/L*1.1,nz=(X-x)/L*1.1,N=Math.ceil(L/1.1),base=pos.length/3;for(let i=0;i<=N;i++){let px=x+(X-x)*i/N,pz=z+(Z-z)*i/N;for(let t of [-1,1]){let u=px+nx*t,v=pz+nz*t;pos.push(u,surface(u,v)+.125,v);uv.push(u/2.8,v/2.8)}if(i<N){let j=base+i*2;ix.push(j,j+2,j+1,j+1,j+2,j+3)}}}
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();soil.side=T.DoubleSide;let o=new T.Mesh(g,soil);o.visible=!r.deleted;o.receiveShadow=true;scene.add(o);r.n3Access=o
}
function n3RingTerrainPlan(){
 // Keep original native terrain site and four measured moat crossings. Adapt port to surveyed shoreline.
 let p=n3RingPlan;if(!p)return;let port=p.lots.filter(l=>l.zone==='puerto'),land=port.filter(l=>!/^ship|^dock-b$/.test(l.asset));
 let zs=[-130,-95,-60,-25,25,65,105,140];land.forEach((l,i)=>{l.x=244;l.z=zs[i]??(160+(i-land.length)*15);l.rot=Math.PI/2});
 let dock=port.find(l=>l.asset==='dock-b');if(dock){dock.x=268;dock.z=0;dock.rot=0}
 let ships=port.filter(l=>/^ship/.test(l.asset));ships.forEach((l,i)=>{l.x=292+i*10;l.z=-21+i*29;l.rot=Math.PI/2});
 p.roads=p.roads.filter(r=>!r.points.every(q=>q[0]>=254&&Math.abs(q[1])<1));p.roads.push({points:[[238,-150],[238,150]],width:7,type:'marble'},{points:[[238,0],[256,0]],width:8,type:'marble'});
 for(let a of p.access){let l=p.lots.find(v=>v.id===a.owner);if(l?.zone==='puerto')a.points[a.points.length-1]=[238,l.z];n3RingRoads.set(a.owner,a.points.at(-1))}
}
function n3RingBridge(){for(let g of n3RingOriginal.gates){let [ax,az]=g.a,[bx,bz]=g.b,ha=surface(ax,az),hb=surface(bx,bz),len=Math.hypot(bx-ax,bz-az),mb=new MeshBuilder();viaduct(mb,surface,ax,az,bx,bz,ha,{width:12,span:12,detail:1,parapet:true,balusters:true,slope:(hb-ha)/len});nativeMesh(mb);masterBridges.push({a:g.a,b:g.b,len,ha,hb,width:12})}}
async function n3RingBuild(){if(!n3RingPlan){zones.guild={x:0,z:0};zones[-1]={x:0,z:0};zones[1]={x:0,z:0};return}
 n3RingTerrainPlan();for(let r of n3RingPlan.roads)road(r.points,r.width,r.type,r.points.length>2);n3RingBridge();
 for(let l of n3RingPlan.lots){let floating=/^ship/.test(l.asset),offset=floating?-.04-surface(l.x,l.z):l.asset==='dock-b'?1.8-surface(l.x,l.z):0;try{let r=await edBuildRecord({id:l.id,kind:'n3building',name:l.asset,x:l.x,z:l.z,rot:l.rot,scale:l.scale,offset,deleted:false});r.n3Lot=l;r.base=edState(r);n3RingEntryAccess(r)}catch(e){n3RingIssues.push(l.id+': '+e.message)}}
 if(n3RingIssues.length)throw Error('Exteriores incompletos: '+n3RingIssues.length+' · '+n3RingIssues[0]);zones.guild={x:0,z:-9};zones[-1]={x:0,z:40};zones[1]={x:238,z:0};for(let d of [{kind:'granjas',x:0,z:300},{kind:'aserraderos',x:0,z:-300},{kind:'mineria',x:-300,z:0}])industry.push(d);masterNature()
}
function n3RingGate(r,open){let n=0;r.native.traverse(o=>{if(o.isMesh&&/Door_Hinge|N3_GATE_LEAF/.test(o.name+' '+(o.userData?.sourceName||''))){o.visible=!open;n++}});if(n){r.n3GateOpen=open;return true}return false}
function n3RingCollision(x,z){for(let r of edRecords.values()){if(r.kind!=='n3building'||r.deleted||!r.n3Meta)continue;let c=Math.cos(r.rot),s=Math.sin(r.rot),dx=(x-r.x)/r.scale,dz=(z-r.z)/r.scale,u=dx*c-dz*s,v=dx*s+dz*c,b=r.n3Meta.bounds;
 if(r.name==='city-wall-b'){if(Math.abs(u)<6.3&&Math.abs(v)<1.9)return true;continue}
 if(r.name==='city-gate-b'){if(Math.abs(v)<2.2&&Math.abs(u)<11.2&&(!r.n3GateOpen||Math.abs(u)>2.6))return true;continue}
 if(r.n3Meta.open)continue;if(u>b.min[0]+.65&&u<b.max[0]-.65&&v>b.min[2]+.65&&v<b.max[2]-.65){let d=r.n3Meta.door;if(d&&Math.abs(u-d.x)<d.w/2+.3&&v<=d.z+.15)continue;return true}
 }return false}
function n3RingNear(){if(!player||aerial||edActive)return null;let p=player.g.position,best=null,dist=7;for(let r of edRecords.values()){if(r.kind!=='n3building'||r.deleted||r.n3Meta?.open&&r.name!=='city-gate-b')continue;let d=n3RingDoor(r);if(!d)continue;let q=Math.hypot(d.x-p.x,d.z-p.z);if(q<dist){dist=q;best=r}}return best}
function n3RingPrompt(){if(!PN3||n3RingInner||n3RingBusy)return;let r=n3RingNear();$('use').textContent=r?(r.name==='city-gate-b'?(r.n3GateOpen?'CERRAR':'ABRIR'):'ENTRAR'):'USAR'}
async function n3RingEnter(r){if(n3RingBusy||n3RingInner||!r?.n3Meta?.door||r.n3Meta.open)return false;n3RingBusy=true;$('use').textContent='CARGANDO…';let root=null;
 try{root=await n3RingGLB(r.name,true);let s=new T.Scene();s.background=new T.Color(0x20202a);let hemi=new T.HemisphereLight(0xffeed9,0x60596f,2.4),sun=new T.DirectionalLight(0xffdfbc,2.0);sun.position.set(5,12,-7);s.add(hemi,sun,root);let d=r.n3Meta.door,p=new T.Vector3(d.x,d.y||0,d.z+1.25);n3RingInner={scene:s,root,p,r,returnPosition:player.g.position.clone(),returnYaw:yaw,returnCamera:camera.position.clone(),returnRotation:camera.quaternion.clone()};aerial=false;keys={};joy=[0,0];yaw=Math.PI;camera.position.set(p.x,p.y+1.63,p.z);camera.lookAt(p.x,p.y+1.63,p.z+1);$('use').textContent='SALIR';$('info').textContent=r.n3Meta.label+' · vista interior bajo demanda';$('view').disabled=true;$('edToggle').disabled=true;return true
 }catch(e){$('info').textContent='Interior no disponible: '+e.message;$('use').textContent='ENTRAR';return false}finally{n3RingBusy=false}}
function n3RingDispose(root){let gs=new Set(),ms=new Set(),ts=new Set();root.traverse(o=>{if(o.geometry)gs.add(o.geometry);for(let m of Array.isArray(o.material)?o.material:[o.material])if(m){ms.add(m);for(let v of Object.values(m))if(v?.isTexture)ts.add(v)}});for(let t of ts)t.dispose();for(let m of ms)m.dispose();for(let g of gs)g.dispose()}
function n3RingExit(){if(!n3RingInner)return false;let v=n3RingInner;n3RingInner=null;n3RingDispose(v.root);player.g.position.copy(v.returnPosition);yaw=v.returnYaw;camera.position.copy(v.returnCamera);camera.quaternion.copy(v.returnRotation);keys={};joy=[0,0];$('view').disabled=false;$('edToggle').disabled=false;$('use').textContent='ENTRAR';$('info').textContent='De vuelta en Arvelia';return true}
function n3RingInteriorFrame(dt){let v=n3RingInner,p=v.p,b=v.r.n3Meta.bounds,m=v.r.n3Meta,d=m.door;
 let x=(keys.d||keys.arrowright?1:0)-(keys.a||keys.arrowleft?1:0)+joy[0],z=(keys.s||keys.arrowdown?1:0)-(keys.w||keys.arrowup?1:0)+joy[1],l=Math.max(1,Math.hypot(x,z)),dx=(x*Math.cos(yaw)+z*Math.sin(yaw))/l*dt*3.1,dz=(-x*Math.sin(yaw)+z*Math.cos(yaw))/l*dt*3.1;
 function ok(x,z){return x>b.min[0]+.3&&x<b.max[0]-.3&&z>b.min[2]+.3&&z<b.max[2]-.3&&!m.solid?.some(q=>Math.abs(x-q[0])<q[2]/2+.20&&Math.abs(z-q[1])<q[3]/2+.20)}
 if(ok(p.x+dx,p.z))p.x+=dx;if(ok(p.x,p.z+dz))p.z+=dz;camera.position.set(p.x,p.y+1.63,p.z);camera.lookAt(p.x-Math.sin(yaw),p.y+1.63+(pitch-.43),p.z-Math.cos(yaw));renderer.render(v.scene,camera)
}
function n3RingUse(){if(!PN3)return false;if(n3RingInner)return n3RingExit();let r=n3RingNear();if(!r)return false;if(r.name==='city-gate-b'){if(!n3RingGate(r,!r.n3GateOpen))$('info').textContent='Hojas originales pendientes de validación';return true}void n3RingEnter(r);return true}
function n3RingBind(){if(!PN3)return;$('n3RingImport').onclick=()=>$('n3RingFile').click();$('n3RingFile').onchange=async()=>{let f=$('n3RingFile').files[0];if(!f)return;let status=$('n3RingStatus');try{status.textContent='Validando 70 escenas…';let a=await n3RingArchive(f);await a.reader.close();await n3RingStore(f);location.reload()}catch(e){status.textContent=e.message; $('n3RingFile').value=''}};$('n3RingStatus').textContent=n3RingPlan?'70 modelos propios · interiores no precargados':'Importá el ZIP privado N3';}
function n3RingDiag(){return{active:PN3,package:!!n3RingPlan,types:n3RingRegistry.length,records:[...edRecords.values()].filter(r=>r.kind==='n3building'&&!r.deleted).length,interiorActive:!!n3RingInner,reads:{...n3RingReads},issues:n3RingIssues,storageKey:ED_KEY}}
