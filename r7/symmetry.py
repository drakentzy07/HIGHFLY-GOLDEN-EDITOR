from pathlib import Path
import json,hashlib
p=Path('site');f=p/'game.js';s=f.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
rep("PIDEAL=P06Q.get('world')==='ideal';","PIDEAL=P06Q.get('world')==='ideal',PSYM=P06Q.get('world')==='symmetry';")
rep("PIDEAL?'ideal-v1':'arvelia'),edRay","PSYM?'symmetry-v1':PIDEAL?'ideal-v1':'arvelia'),edRay")
rep("masterPlan=await json(PIDEAL?'./arvelia-ideal.json':'./master-plan.json')","masterPlan=await json(PSYM?'./arvelia-symmetry.json':PIDEAL?'./arvelia-ideal.json':'./master-plan.json')")
rep("road(pts,r.width,r.type,PIDEAL&&r.curve)","road(pts,r.width,r.type,(PIDEAL||PSYM)&&r.curve)")
rep("if(PIDEAL){let r=edRecords.get(p.editorId);","if(PIDEAL||PSYM){let r=edRecords.get(p.editorId);")
rep("if(!PIDEAL)for(let m of masterPlan.markets)","if(!PIDEAL&&!PSYM)for(let m of masterPlan.markets)")
rep("function masterShopUpdate(){if(PIDEAL)return;","function masterShopUpdate(){if(PIDEAL||PSYM)return;")
rep("if(PIDEAL){idealSignUpdate(r);","if(PIDEAL||PSYM){idealSignUpdate(r);")
rep("surface(x,z)+3.7+r.offset,z);r.idealSign.rotation","surface(x,z)+(PSYM?(l.signHeight||3.7):3.7)+r.offset,z);r.idealSign.rotation")
rep("if(PIDEAL)throw Error('Character pack not included in this editor release')","if(PIDEAL||PSYM)throw Error('Character pack not included in this editor release')")
rep("edBind();p06Bind();idealBind();if(PIDEAL)","edBind();p06Bind();idealBind();if(PSYM){$('site').textContent='ARVELIA ORIGINAL · SIMETRÍA V1';$('stats').textContent=masterPlan.lots.length+' conjuntos originales · accesos alineados · 4 puertas';edToggle();edCameraPreset(true)}if(PIDEAL)")
rep('<button id="p06Original">Arvelia original</button>','<button id="p06Original">Arvelia original</button><button id="symOpen">ARVELIA SIMETRÍA V1</button>')
rep("$('p06Original').onclick=()=>location.href=location.pathname;","$('p06Original').onclick=()=>location.href=location.pathname;$('symOpen').onclick=()=>location.href=location.pathname+'?world=symmetry';")
rep("world:PIDEAL?'ideal-v1':P06CLEAN?'clean':'arvelia'","world:PSYM?'symmetry-v1':PIDEAL?'ideal-v1':P06CLEAN?'clean':'arvelia'")
rep("if((PIDEAL&&o.world!=='ideal-v1'||!PIDEAL&&o.world==='ideal-v1')","if((PSYM&&o.world!=='symmetry-v1'||!PSYM&&o.world==='symmetry-v1'||PIDEAL&&o.world!=='ideal-v1'||!PIDEAL&&o.world==='ideal-v1')")
rep("window.__p06={ready:true,","window.__p06={ready:true,symmetry:()=>({active:PSYM,editor:edActive,storageKey:ED_KEY,plan:PSYM?masterPlan.audit:null,lotCount:masterPlan.lots.length,shops:masterPlan.shops.length,curves:roads.filter(r=>r.curved).length,signs:idealSigns.length,modelErrors,interior:!!n3Root}),")
f.write_text(s)
m=p/'RELEASE-MANIFEST.json';j=json.loads(m.read_text());j['release']='GOLDEN R9 ORIGINAL SYMMETRY'
for n in ['game.js','arvelia-symmetry.json']:j['files'][n]=hashlib.sha256((p/n).read_bytes()).hexdigest()
m.write_text(json.dumps(j,ensure_ascii=False,indent=2))
print('R9 route and independent editor namespace')
