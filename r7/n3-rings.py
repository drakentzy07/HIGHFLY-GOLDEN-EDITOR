from pathlib import Path
import json,hashlib
p=Path('site');f=p/'game.js';s=f.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:150],s.count(a))
 s=s.replace(a,b,1)
rep("PSYM=P06Q.get('world')==='symmetry';","PSYM=P06Q.get('world')==='symmetry',PN3=P06Q.get('world')==='n3rings';")
rep("PSYM?'symmetry-v1':PIDEAL?'ideal-v1':'arvelia'),edRay","PN3?'n3rings-v1':PSYM?'symmetry-v1':PIDEAL?'ideal-v1':'arvelia'),edRay")
rep("function heroicLevel(x,z){if(P06CLEAN)","function heroicLevel(x,z){if(P06CLEAN||PN3)")
rep("if(type==='soil'){soil.side=T.DoubleSide;strip(-width/2,width/2,.10,soil)}else{","if(type==='soil'){soil.side=T.DoubleSide;strip(-width/2,width/2,.10,soil)}else if(type==='marble'){strip(-width/2,width/2,.12,infraMarbleMat())}else{")
rep("function pass(x,z){if(sourceCollision","function pass(x,z){if(PN3&&n3RingCollision(x,z))return false;if(sourceCollision")
rep("function use(){if(n3Use())","function use(){if(n3RingUse())return;if(n3Use())")
rep("requestAnimationFrame(tick);if(frames%10===0","requestAnimationFrame(tick);if(PN3&&n3RingInner){n3RingInteriorFrame(Math.min(.05,clock.getDelta()));return}if(PN3&&frames%10===0)n3RingPrompt();if(frames%10===0")
rep("if(PIDEAL||PSYM)throw Error('Character pack not included in this editor release')","if(PIDEAL||PSYM||PN3)throw Error('Character pack not included in this editor release')")
rep("try{if(v.kind==='infra'){","try{if(v.kind==='n3building'){let a=await n3RingExterior(v.name),o=new T.Group(),b=new T.Box3().setFromObject(a);if(b.isEmpty())throw Error('Exterior N3 vacío');a.position.y-=b.min.y;o.add(a);o.position.set(v.x,surface(v.x,v.z),v.z);o.rotation.y=v.rot;o.scale.setScalar(v.scale);o.traverse(n=>{if(n.isMesh){n.castShadow=false;n.receiveShadow=true}});scene.add(o);edTrackNative(r,o,null);r.n3Meta=n3RingMeta.get(v.name);r.n3Lot=n3RingPlan?.lots.find(l=>l.id===r.id)}else if(v.kind==='infra'){")
rep("['prefab','native','piece','source','leon','infra'].includes(v.kind)","['prefab','native','piece','source','leon','infra','n3building'].includes(v.kind)")
rep("if(PIDEAL||PSYM){idealSignUpdate(r);","if(PN3&&r.kind==='n3building')n3RingEntryAccess(r);if(PIDEAL||PSYM){idealSignUpdate(r);")
rep("if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon')root.add(leonMake(c.id));","if(c.kind==='n3building')root.add(await n3RingExterior(c.id));else if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon')root.add(leonMake(c.id));")
rep("if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon'){root.add(leonMake(c.id))}","if(c.kind==='n3building')root.add(await n3RingExterior(c.id));else if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon'){root.add(leonMake(c.id))}")
rep("try{sourceSet(await kkGetModels())}catch(e){console.warn('SOURCE local',e)}for(let b of blocks)","try{sourceSet(await kkGetModels())}catch(e){console.warn('SOURCE local',e)}if(PN3){edCatalogue=edCatalogue.filter(q=>q.kind!=='prefab'&&!(q.kind==='piece'&&/building-|castle|church|house|home|tower|market|windmill|watermill|lumbermill|mine|smithy/.test(q.id))&&!(q.kind==='source'&&q.isBuilding));edCatalogue.unshift(...n3RingRegistry.map(v=>({id:v.id,kind:'n3building',label:'N3 · '+v.label,category:v.category})));$('edKind').add(new Option('Edificios propios N3','n3building'));$('edKind').value='n3building'}for(let b of blocks)")
rep("world:PSYM?'symmetry-v1':PIDEAL?'ideal-v1':P06CLEAN?'clean':'arvelia'","world:PN3?'n3rings-v1':PSYM?'symmetry-v1':PIDEAL?'ideal-v1':P06CLEAN?'clean':'arvelia'")
rep("if((PSYM&&o.world!=='symmetry-v1'||","if((PN3&&o.world!=='n3rings-v1'||!PN3&&o.world==='n3rings-v1'||PSYM&&o.world!=='symmetry-v1'||")
rep("if(P06CLEAN){geometry();zones.guild","if(PN3){geometry();await n3RingBuild()}else if(P06CLEAN){geometry();zones.guild")
rep("edBind();p06Bind();idealBind();if(PSYM)","edBind();p06Bind();idealBind();n3RingBind();if(PN3){$('site').textContent='ARVELIA N3 · CINCO ANILLOS';$('stats').textContent=n3RingPlan?'70 modelos propios · '+n3RingDiag().records+' conjuntos · 0 interiores cargados':'Sin paquete local · importá el ZIP N3';edToggle();edCameraPreset(true)}if(PSYM)")
rep('<button id="p06Original">Arvelia original</button>','<button id="p06Original">Arvelia original</button><button id="n3RingOpen">ARVELIA N3</button>\'+(PN3?\'<button id="n3RingImport">IMPORTAR CATÁLOGO N3</button><input id="n3RingFile" type="file" accept=".zip" hidden><span id="n3RingStatus"></span>\':\'\')+\'')
rep("$('p06Original').onclick=()=>location.href=location.pathname;","$('p06Original').onclick=()=>location.href=location.pathname;$('n3RingOpen').onclick=()=>location.href=location.pathname+'?world=n3rings';")
rep("window.__p06={ready:true,","window.__p06={ready:true,n3rings:n3RingDiag,n3RingPreviewEnter:id=>{let r=edRecords.get(id);return n3RingEnter(r)},n3RingPreviewExit:n3RingExit,")
rep("site=masterPlan.site;if(P06CLEAN)","site=masterPlan.site;if(PN3){n3RingOriginal=masterPlan;await n3RingRead();masterPlan={...masterPlan,lots:(n3RingPlan?.lots||[]).map(l=>({...l,name:l.asset,sector:l.zone})),roads:[],access:[],ports:[],ships:[],markets:[],shops:[],foros:[],sectors:[],audit:{}}}if(P06CLEAN)")
# Keep original world imports and defaults untouched; append runtime before asynchronous bootstrap.
anchor='try{await loadTerrain();masterPlan='
assert s.count(anchor)==1
s=s.replace(anchor,Path('r7/n3-rings-runtime.js').read_text()+'\n'+anchor,1)
f.write_text(s)
m=p/'RELEASE-MANIFEST.json';j=json.loads(m.read_text());j['release']='GOLDEN R10 N3 DUAL SCENE ADAPTER';j['files']['game.js']=hashlib.sha256(f.read_bytes()).hexdigest();m.write_text(json.dumps(j,ensure_ascii=False,indent=2))
print('N3_RINGS_ADAPTER_OK: private ZIP, own building editor records, lazy isolated interior scene')
