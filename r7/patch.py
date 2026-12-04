from pathlib import Path
import json,hashlib
p=Path('site')
f=p/'game.js';s=f.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# Keep one toolbar and one selection state. Ghosts never mutate persisted records.
ghost="""let r7Preview=null,r7Hover=null,r7Epoch=0;
function r7Clear(){r7Epoch++;if(!r7Preview)return;let q=r7Preview;r7Preview=null;scene.remove(q.group);for(let m of q.materials)m.dispose();for(let [m,i,v] of q.instances){m.setMatrixAt(i,v);m.instanceMatrix.needsUpdate=true;m.boundingSphere=null;m.boundingBox=null}for(let [o,v] of q.hidden)o.visible=v;}
function r7Group(){let group=new T.Group();group.visible=false;scene.add(group);return {group,materials:[],instances:[],hidden:[],record:null,angle:0}}
function r7Mesh(q,mesh,matrix){let mats=(Array.isArray(mesh.material)?mesh.material:[mesh.material]).map(m=>{let c=m.clone();c.transparent=true;c.opacity=.53;c.depthWrite=false;c.emissive?.setHex(0x182640);q.materials.push(c);return c});let g=new T.Mesh(mesh.geometry,Array.isArray(mesh.material)?mats:mats[0]);g.matrixAutoUpdate=false;g.matrix.copy(matrix);g.castShadow=false;g.receiveShadow=false;q.group.add(g)}
function r7Existing(r){r7Clear();if(!r||r.deleted||r.locked)return;let q=r7Group();r7Preview=q;q.record=r.id;q.angle=r.rot;q.originY=surface(r.x,r.z);q.group.position.set(r.x,q.originY,r.z);let inv=new T.Matrix4().makeTranslation(-r.x,-q.originY,-r.z);
for(let b of r.bindings){let m=new T.Matrix4();b.im.getMatrixAt(b.j,m);b.im.updateMatrixWorld(true);r7Mesh(q,b.im,inv.clone().multiply(b.im.matrixWorld).multiply(m));q.instances.push([b.im,b.j,m]);b.im.setMatrixAt(b.j,edZero);b.im.instanceMatrix.needsUpdate=true;b.im.boundingBox=null;b.im.boundingSphere=null}
let roots=[...(r.parts||[]).map(v=>v.node),...(r.native?[r.native]:[])];for(let o of roots){o.updateMatrixWorld(true);o.traverse(m=>{if(m.isMesh&&m.visible)r7Mesh(q,m,inv.clone().multiply(m.matrixWorld))});q.hidden.push([o,o.visible]);o.visible=false}q.group.visible=true;edBox.visible=edMarker.visible=false;}
async function r7Addition(){r7Clear();if(!edPending||edMode!=='add')return;let c=edPending,epoch=r7Epoch,root=new T.Group(),q=null;try{if(c.kind==='leon')root.add(leonMake(c.id));else if(c.kind==='source')root.add(await kkLoadAsset(c.id));else if(c.kind==='native')root.add((await loadUnsungOriginal(c.id,n=>NATIVE+'highfly/'+n)).clone(true));else {let rows=c.kind==='piece'?[{piece:c.id}]:prefabs[c.id]?.pieces||[];for(let v of rows){let o=(await model(v.piece)).clone(true);o.position.set(v.x||0,v.y||0,v.z||0);o.rotation.set(v.tilt?.[0]||0,v.rot||0,v.tilt?.[1]||0,'YXZ');o.scale.setScalar(v.scale||1);root.add(o)}}if(epoch!==r7Epoch||edMode!=='add'||edPending!==c)return;root.updateMatrixWorld(true);let b=new T.Box3().setFromObject(root);if(b.isEmpty())return;q=r7Group();r7Preview=q;let center=b.getCenter(new T.Vector3()),shift=new T.Matrix4().makeTranslation(c.kind==='source'?-center.x:0,-b.min.y,c.kind==='source'?-center.z:0);root.traverse(m=>{if(m.isMesh&&m.visible)r7Mesh(q,m,shift.clone().multiply(m.matrixWorld))});q.group.scale.setScalar(c.kind==='prefab'?S:1);if(r7Hover)r7Position(r7Hover); }catch(e){if(q===r7Preview)r7Clear();console.warn('Vista previa',e.message)}}
function r7Position(p,rot){if(!r7Preview||!p)return;let q=r7Preview;q.group.visible=true;q.group.position.set(p.x,surface(p.x,p.z),p.z);q.group.rotation.y=q.record?(rot??q.angle)-q.angle:p06Yaw}
function r7Buttons(){let r=edRecords.get(edSelected),ok=!!(r&&!r.deleted&&!r.locked);for(let id of ['edMove','edRotate','edDuplicate','edDelete','edFocus'])$(id).disabled=!ok;for(let id of ['edTurnL','edTurnR'])$(id).disabled=!ok&&edMode!=='add';$('edMenu2').setAttribute('aria-expanded',String(!$('edPanel').classList.contains('collapsed')));}
function r7Turn(d){if(edMode==='add'){p06Yaw+=d*Math.PI/4;if(r7Hover)r7Position(r7Hover);edStatus('Giro de colocación '+Math.round(p06Yaw*180/Math.PI)+'°')}else edMutate(r=>r.rot+=d*Math.PI/4)}
"""
rep("function edChoose(r){edSelected=r?.id||null;edUpdateSelection()}",ghost+"function edChoose(r){r7Clear();edSelected=r?.id||null;edUpdateSelection();r7Buttons()}")
rep("function edSetMode(m){edMode=m;","function edSetMode(m){r7Clear();edMode=m;")
rep("Tocá o arrastrá sobre el terreno para mover el conjunto.","Mové el cursor para previsualizar · clic para confirmar · Esc cancela.")
rep("Arrastrá horizontalmente para girar.","Arrastrá horizontalmente o usá ±45°.")
rep("Tocá el terreno para colocar el elemento del catálogo.'}","Tocá el terreno para colocar · arrastrá una muralla para repetir.';edUpdateSelection();if(m==='move')r7Existing(edRecords.get(edSelected));if(m==='add')r7Addition();r7Buttons()}")
rep("async function edUndo(redo=false){","async function edUndo(redo=false){r7Clear();if(edActive)edSetMode('select');")
rep("function edMutate(f){let r=","function edMutate(f){r7Clear();let r=")
rep("edApply(r);edHistoryPush(before)}","edApply(r);edHistoryPush(before);if(edMode==='move')r7Existing(r);r7Buttons()}")
rep("function edToggle(){if(!edReady","function edToggle(){r7Clear();if(!edReady")
rep("async function p06Place(a,b){if(edBusy||!edPending)return false;","async function p06Place(a,b){if(edBusy||!edPending)return false;r7Clear();")
a=s.index("let dom=renderer.domElement;dom.addEventListener('pointerdown'",s.index("function edBind()"))
b=s.index(" $('edView3D').onclick",a)
s=s[:a]+"""let dom=renderer.domElement;
function r71Point(d,e){let p=edGround(e);if(!p)return null;return {x:clamp(p.x+d.grabX,-terrainGrid.sx/2+1,terrainGrid.sx/2-1),z:clamp(p.z+d.grabZ,-terrainGrid.sz/2+1,terrainGrid.sz/2-1)}}
dom.addEventListener('pointerdown',e=>{if(!edActive||edBusy||e.button>0||edDown)return;let r=edRecords.get(edSelected);edDown={x:e.clientX,y:e.clientY,id:e.pointerId,mode:edMode,rot:r?.rot,before:edSnapshot(),moved:false};if(edMode==='select'){let hit=edHit(e),ground=edGround(e);if(hit&&!hit.deleted&&!hit.locked&&ground){edChoose(hit);edDown.mode='direct';edDown.grabX=hit.x-ground.x;edDown.grabZ=hit.z-ground.z;edDown.target=hit.id;dom.setPointerCapture(e.pointerId);e.preventDefault();e.stopImmediatePropagation();return}}if(edMode==='add')p06Start=edGround(e);if(edMode!=='select'){dom.setPointerCapture(e.pointerId);e.preventDefault()}},true);
dom.addEventListener('pointermove',e=>{if(!edActive||edBusy)return;let d=edDown;if(d&&d.id!==e.pointerId)return;if(d&&Math.hypot(e.clientX-d.x,e.clientY-d.y)>6)d.moved=true;if(d?.mode==='direct'){e.stopImmediatePropagation();if(!d.moved)return;let r=edRecords.get(d.target);if(!r7Preview)r7Existing(r);let pt=r71Point(d,e);if(pt)r7Position(pt);return}if(edMode==='select')return;let p=edGround(e);if(p){r7Hover=p;if(edMode==='move'||edMode==='add')r7Position(p)}if(d?.mode==='rotate'&&d.moved){let r=edRecords.get(edSelected);if(r){if(!r7Preview)r7Existing(r);r7Position({x:r.x,z:r.z},Math.round((d.rot+(e.clientX-d.x)*.012)/(Math.PI/4))*Math.PI/4)}}},true);
dom.addEventListener('pointerup',e=>{if(!edActive||!edDown||edDown.id!==e.pointerId)return;let d=edDown;edDown=null;if(edBusy)return;if(d.mode==='direct'){e.stopImmediatePropagation();let r=edRecords.get(d.target),pt=d.moved?r71Point(d,e):null;r7Clear();if(r&&pt&&!r.deleted&&!r.locked){r.x=pt.x;r.z=pt.z;edApply(r);edHistoryPush(d.before)}edUpdateSelection();r7Buttons();return}if(d.mode==='select'){if(!d.moved)edChoose(edHit(e));return}if(d.mode==='add'){let p=edGround(e);if(p&&edPending)p06Place(p06Start||p,p);p06Start=null;return}let r=edRecords.get(edSelected);if(!r||r.deleted||r.locked)return;let p=edGround(e);r7Clear();if(d.mode==='move'&&p){r.x=clamp(p.x,-terrainGrid.sx/2+1,terrainGrid.sx/2-1);r.z=clamp(p.z,-terrainGrid.sz/2+1,terrainGrid.sz/2-1);edApply(r);edHistoryPush(d.before)}else if(d.mode==='rotate'&&d.moved){r.rot=Math.round((d.rot+(e.clientX-d.x)*.012)/(Math.PI/4))*Math.PI/4;edApply(r);edHistoryPush(d.before)}edSetMode('select');edUpdateSelection()},true);
dom.addEventListener('pointercancel',()=>{edDown=null;p06Start=null;if(edActive){edSetMode('select');edUpdateSelection()}});
"""+s[b:]
rep("$('edCollapse').onclick=()=>$('edPanel').classList.toggle('collapsed');","$('edMenu2').onclick=()=>{$('edPanel').classList.toggle('collapsed');r7Buttons()};")
rep("$('edFocus').onclick=edFocus;","$('edFocus').onclick=()=>{r7Clear();edSetMode('select');edUpdateSelection();edFocus()};")
rep("for(let [id,f] of [['edLeft',r=>r.x-=.5],['edRight',r=>r.x+=.5],['edUp',r=>r.z-=.5],['edDown',r=>r.z+=.5],['edTurnL',r=>r.rot-=Math.PI/4],['edTurnR',r=>r.rot+=Math.PI/4],['edDelete',r=>r.deleted=true]])$(id).onclick=()=>edMutate(f);","$('edTurnL').onclick=()=>r7Turn(-1);$('edTurnR').onclick=()=>r7Turn(1);$('edDelete').onclick=()=>{edMutate(r=>r.deleted=true);edChoose(null);edSetMode('select')};")
rep("if(k==='escape'){edPending=null;edChoose(null);edSetMode('select');edCatRender();return}","if(k==='escape'){edDown=null;p06Start=null;edPending=null;r7Clear();edSetMode('select');edUpdateSelection();edCatRender();return}")
rep("p06Yaw+=(k==='q'?-1:1)*Math.PI/4;edStatus('Giro de colocación '+Math.round(p06Yaw*180/Math.PI)+'°');","r7Turn(k==='q'?-1:1);")
rep("$('edFile').onchange=async()=>{if(edBusy)return;","$('edFile').onchange=async()=>{if(edBusy)return;r7Clear();edSetMode('select');")
rep("GOLDEN P0.6 · PROTOTIPO","GOLDEN R7.1 · ARRASTRE DIRECTO")
rep('<button id="p06Left">↶ 45°</button><button id="p06Right">45° ↷</button>',"")
rep("$('p06Left').onclick=()=>{p06Yaw-=Math.PI/4;edStatus('Giro '+Math.round(p06Yaw*180/Math.PI)+'°')};$('p06Right').onclick=()=>{p06Yaw+=Math.PI/4;edStatus('Giro '+Math.round(p06Yaw*180/Math.PI)+'°')};","")
# Accurate centered orthographic thumbnails, with sRGB render target and visible names.
rep("new T.WebGLRenderTarget(192,144,{depthBuffer:true})","new T.WebGLRenderTarget(288,216,{depthBuffer:true,colorSpace:T.SRGBColorSpace})")
rep("edThumbScene.background=new T.Color(0x25374b)","edThumbTarget.texture.colorSpace=T.SRGBColorSpace;edThumbScene.background=new T.Color(0x41536a)")
rep("new T.PerspectiveCamera(38,192/144,.01,5000)","new T.OrthographicCamera(-1,1,1,-1,.01,5000)")
a=s.index(" const g=new T.CircleGeometry(span*.83")
b=s.index(" let prev=renderer.getRenderTarget()",a)
s=s[:a]+""" const g=new T.CircleGeometry(.01,8),m=new T.MeshBasicMaterial({visible:false}),base=new T.Mesh(g,m);base.visible=false;root.traverse(ensureMorph);edThumbScene.add(root,base);
 let target=new T.Vector3(0,size.y*.5,0),dist=span*3;edThumbCamera.position.copy(target).add(new T.Vector3(.72,.52,.84).normalize().multiplyScalar(dist));edThumbCamera.lookAt(target);edThumbCamera.updateMatrixWorld(true);root.updateMatrixWorld(true);
 let bb=new T.Box3().setFromObject(root),lo=new T.Vector2(Infinity,Infinity),hi=new T.Vector2(-Infinity,-Infinity);for(let x of [bb.min.x,bb.max.x])for(let y of [bb.min.y,bb.max.y])for(let z of [bb.min.z,bb.max.z]){let v=new T.Vector3(x,y,z).applyMatrix4(edThumbCamera.matrixWorldInverse);lo.min(new T.Vector2(v.x,v.y));hi.max(new T.Vector2(v.x,v.y))}let w=Math.max(.1,hi.x-lo.x),h=Math.max(.1,hi.y-lo.y),aspect=288/216,hh=Math.max(h,w/aspect)*.57,cx=(hi.x+lo.x)/2,cy=(hi.y+lo.y)/2;edThumbCamera.left=cx-hh*aspect;edThumbCamera.right=cx+hh*aspect;edThumbCamera.top=cy+hh;edThumbCamera.bottom=cy-hh;edThumbCamera.near=Math.max(.01,span*.005);edThumbCamera.far=dist*8;edThumbCamera.updateProjectionMatrix();
"""+s[b:]
a=s.index(" let prev=renderer.getRenderTarget()",s.index("async function edThumbnail"))
b=s.index("function edVisualCatalogue()",a)
s=s[:a]+s[a:b].replace("192","288").replace("144","216").replace("143-y","215-y")+s[b:]
rep("img.width=192;img.height=144","img.width=288;img.height=216")
# QA-visible diagnostic does not expose private assets or alter state.
rep("window.__p06={ready:true,","window.__p06={ready:true,hitAt:(x,y)=>edHit({clientX:x,clientY:y})?.id||null,ui:()=>({mode:edMode,selected:edSelected,ghost:!!r7Preview?.group.visible,ghostMeshes:r7Preview?.group.children.length||0,ghostX:r7Preview?.group.position.x,ghostZ:r7Preview?.group.position.z,opacity:r7Preview?.materials[0]?.opacity,record:edSelected?edState(edRecords.get(edSelected)):null}),")
f.write_text(s)
h=p/'index.html';s=h.read_text()
rep("EDITOR DE MUNDOS · P0.6 GOLDEN <button id=\"edCollapse\">☰</button>","EDITOR DE MUNDOS · GOLDEN R7.1")
a=s.index('<div class="edGrid"><button id="edLeft">')
b=s.index('<div id="edWarning">',a)
s=s[:a]+s[b:]
rep('<button id="edFocus2" onclick="document.getElementById(\'edFocus\').click()">ENFOCAR</button><button id="edMenu2" onclick="document.getElementById(\'edCollapse\').click()">CATÁLOGO</button>','<button id="edFocus">ENFOCAR</button><button id="edMenu2">CATÁLOGO</button><button id="edTurnL">↶ 45°</button><button id="edTurnR">45° ↷</button><button id="edDuplicate">DUPLICAR</button><button id="edDelete">ELIMINAR</button>')
rep('</head>','<style>#edItems{display:grid;grid-auto-rows:max-content;align-content:start;max-height:46dvh;min-height:112px;overflow-y:auto;flex:0 0 auto}#edItems button{display:grid;grid-template-rows:auto auto;min-height:0;height:auto;padding:5px;gap:4px;overflow:visible}#edItems img{width:100%;height:auto;aspect-ratio:4/3;object-fit:contain;background:#41536a}#edItems button span{display:block;min-height:30px;height:auto;white-space:normal;line-height:1.2;color:#ffe7b3;font-size:11px}#edToolbar button:disabled{opacity:.4;cursor:not-allowed}#edToolbar{grid-template-columns:repeat(4,minmax(66px,1fr));max-width:48vw}#edToolbar button{min-height:36px}#edPanel.collapsed{display:none}#edCam{top:112px;right:10px}#p06-tools{max-width:330px}@media(max-height:550px){#edItems{max-height:38dvh}#edToolbar{max-width:50vw;gap:3px}#edToolbar button{min-height:30px;font-size:10px;padding:4px}#edCam{top:102px;right:10px}#edPanel{width:min(290px,36vw)}}</style></head>')
h.write_text(s)
# Update the public release manifest after the deterministic text-only overlay.
m=p/'RELEASE-MANIFEST.json';j=json.loads(m.read_text());j['release']='GOLDEN R7.1 DIRECT DRAG'
for name in ['game.js','index.html']:j['files'][name]=hashlib.sha256((p/name).read_bytes()).hexdigest()
m.write_text(json.dumps(j,ensure_ascii=False,indent=2))
print('R7 overlay applied: single toolbar, record-safe ghosts, larger fitted thumbnails.')
