from pathlib import Path
import json,hashlib
p=Path('site'); f=p/'game.js';s=f.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
code="""const infraSpecs={
 'infra-soil-8':{label:'Camino de tierra · 8 × 4 m',type:'soil',l:8,w:4},
 'infra-soil-16':{label:'Camino de tierra · 16 × 7 m',type:'soil',l:16,w:7},
 'infra-cobble-8':{label:'Camino de adoquín claro · 8 × 4 m',type:'cobble',l:8,w:4},
 'infra-cobble-16':{label:'Camino de adoquín claro · 16 × 7 m',type:'cobble',l:16,w:7},
 'infra-plaza-8':{label:'Piso de adoquín claro · plaza 8 × 8 m',type:'plaza',l:8,w:8},
 'infra-marble-8':{label:'Piso de mármol blanco · 8 × 8 m',type:'marble',l:8,w:8},
 'infra-rail-8':{label:'Riel de tren recto · 8 m',type:'rail',l:8,w:2.6},
 'infra-rail-16':{label:'Riel de tren recto · 16 m',type:'rail',l:16,w:2.6},
 'infra-column-4':{label:'Columna de mármol Unsung · 4 m',type:'column',h:4,r:.42},
 'infra-column-8':{label:'Columna monumental Unsung · 8 m',type:'column',h:8,r:.65}
};
function infraCategory(v){return v.type==='rail'?'Rieles':v.type==='column'?'Estructura':'Caminos'}
function infraCatalog(){return Object.entries(infraSpecs).map(([id,v])=>({id,kind:'infra',label:v.label,category:infraCategory(v),search:infraCategory(v)+' '+(v.type==='cobble'||v.type==='plaza'?'adoquin marmol piedra blanco calle':'')}))}
let infraMarble=null;
function infraMarbleMat(){if(infraMarble)return infraMarble;let c=document.createElement('canvas');c.width=c.height=256;let g=c.getContext('2d');g.fillStyle='#e6e4dc';g.fillRect(0,0,256,256);for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=['#e2e2dd','#eeece4','#dcdedb','#e7e7e5'][(i*3+j)%4];g.fillRect(i*64+1,j*64+1,62,62);g.strokeStyle='#c5c7c3';g.beginPath();g.moveTo(i*64+8,j*64+50);g.lineTo(i*64+30,j*64+30);g.lineTo(i*64+60,j*64+12);g.stroke()}let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;return infraMarble=new T.MeshStandardMaterial({map:t,roughness:.7,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-2})}
function infraStrip(root,l,a,b,y,mat){let g=new T.PlaneGeometry(l,b-a,Math.ceil(l/.5),Math.max(1,Math.ceil((b-a)/.5)));g.rotateX(-Math.PI/2);g.translate(0,y,(a+b)/2);let p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/2.8,p.getZ(i)/2.8);let o=new T.Mesh(g,mat);o.userData.infraDrape=true;o.receiveShadow=true;root.add(o)}
function infraMake(id){let v=infraSpecs[id];if(!v)throw Error('Infraestructura desconocida');let root=new T.Group();root.name=id;let {l,w,type}=v;if(type==='column'){let b=new MeshBuilder();column(b,v.r,v.h,{sides:16});let geo=b.build(),a=geo.getAttribute('aMat'),colors=[],pal=[0xa4a1a0,0xe1ded5,0xe8bd75,0x92798f,0xb2a79b,0xaaa1a5,0x84b6bf,0x514b53];for(let i=0;i<a.count;i++){let c=new T.Color(pal[Math.round(a.getX(i))]??pal[0]);colors.push(c.r,c.g,c.b)}geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));let o=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,roughness:.82,side:T.DoubleSide}));root.add(o);geo.computeBoundingBox();o.position.y=-geo.boundingBox.min.y;return root}
 if(type==='soil'){soil.side=T.DoubleSide;infraStrip(root,l,-w/2,w/2,.10,soil)}
 else if(type==='marble')infraStrip(root,l,-w/2,w/2,.12,infraMarbleMat())
 else if(type==='rail'){let ballast=new T.MeshStandardMaterial({color:0x77736b,roughness:1,side:T.DoubleSide}),wood=new T.MeshStandardMaterial({color:0x624735,roughness:.94}),steel=new T.MeshStandardMaterial({color:0x59616a,roughness:.45,metalness:.65});infraStrip(root,l,-w/2,w/2,.10,ballast);let gs=[];for(let x=-l/2+.3;x<l/2;x+=.65){let g=new T.BoxGeometry(.23,.14,2.2);g.translate(x,.22,0);gs.push(g)}let sleeper=new T.Mesh(mergeGeometries(gs),wood);sleeper.userData.infraDrape=true;root.add(sleeper);gs.forEach(g=>g.dispose());for(let z of [-.72,.72]){let geo=new T.BoxGeometry(l,.13,.12,Math.ceil(l/.5),1,1);geo.translate(0,.36,z);let o=new T.Mesh(geo,steel);o.userData.infraDrape=true;root.add(o)}}
 else {let m=cobbleMaterials();infraStrip(root,l,-w/2,w/2,.12,m.paving);if(type==='cobble'){infraStrip(root,l,-w/2,-w/2+.30,.17,m.rim);infraStrip(root,l,w/2-.30,w/2,.17,m.rim)}}
 root.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=true}});return root}
function infraDrape(r){if(r.kind!=='infra'||!r.native||r.deleted)return;let h=surface(r.x,r.z),c=Math.cos(r.rot),s=Math.sin(r.rot),k=r.scale;r.native.traverse(o=>{if(!o.userData.infraDrape)return;let g=o.geometry,p=g.attributes.position;if(!g.userData.flat)g.userData.flat=Float32Array.from(p.array);let a=g.userData.flat;for(let i=0;i<p.count;i++){let x=a[i*3],z=a[i*3+2],wx=r.x+k*(x*c+z*s),wz=r.z+k*(-x*s+z*c);p.setY(i,a[i*3+1]+(surface(wx,wz)-h)/k)}p.needsUpdate=true;g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere()})}
function infraChain(a,b,c){let v=infraSpecs[c.id];if(!v||!v.l||v.type==='plaza'||v.type==='marble'||Math.hypot(a.x-b.x,a.z-b.z)<.4)return null;let d=Math.hypot(a.x-b.x,a.z-b.z),angle=Math.atan2(b.z-a.z,b.x-a.x),n=Math.max(1,Math.ceil(d/v.l));if(n>120)throw Error('Máximo 120 tramos');return Array.from({length:n},(_,i)=>({x:a.x+(i+.5)*v.l*Math.cos(angle),z:a.z+(i+.5)*v.l*Math.sin(angle),rot:(-angle||0),offset:0}))}
"""
rep("async function edLoadCatalogue(){",code+"\nasync function edLoadCatalogue(){")
rep("...leonCatalog.filter(v=>v.category!=='Arquitectura modular')","...infraCatalog(),...leonCatalog.filter(v=>v.category!=='Arquitectura modular')")
rep("function sourceFilter(x,kind){","function sourceFilter(x,kind){if(kind==='infra-roads')return x.kind==='infra'&&x.category==='Caminos'||x.kind==='piece'&&/\\/path-[a-d]$|floor-dirt-grave/.test(x.id);if(kind==='infra-rails')return x.kind==='infra'&&x.category==='Rieles';if(kind==='infra-structure')return x.kind==='infra'&&x.category==='Estructura'||x.kind==='native'&&/arcade|stairs|balustrade/.test(x.id)||x.kind==='piece'&&/pillar|wall|arch/.test(x.id);")
rep("if(v.kind==='leon'){let o=leonMake(v.name);","if(v.kind==='infra'){let g=infraMake(v.name);g.position.set(v.x,surface(v.x,v.z),v.z);g.rotation.y=v.rot;g.scale.setScalar(v.scale);scene.add(g);edTrackNative(r,g,null)}else if(v.kind==='leon'){let o=leonMake(v.name);")
rep("['prefab','native','piece','source','leon'].includes(v.kind)","['prefab','native','piece','source','leon','infra'].includes(v.kind)")
rep("if(r.foot){r.foot.visible=false;}}","if(r.foot){r.foot.visible=false;}infraDrape(r);}")
rep("async function edThumbnail(c){let root=new T.Group();if(c.kind==='leon')","async function edThumbnail(c){let root=new T.Group();if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon')")
rep("try{if(c.kind==='leon')root.add(leonMake(c.id));","try{if(c.kind==='infra')root.add(infraMake(c.id));else if(c.kind==='leon')root.add(leonMake(c.id));")
rep("if(edSnapshot().length+rows.length>2500)","if(c.kind==='infra'){let chain=infraChain(a,b,c);if(chain)rows=chain;let v=infraSpecs[c.id];for(let r of rows){if(v.l){for(let i=-v.l/2;i<=v.l/2+.001;i+=.5)for(let j of [-v.w/2,0,v.w/2]){let x=r.x+i*Math.cos(r.rot)+j*Math.sin(r.rot),z=r.z-i*Math.sin(r.rot)+j*Math.cos(r.rot);if(Math.abs(x)>=539||Math.abs(z)>=539||surface(x,z)<.15)throw Error('Tramo fuera de terreno seco')}}}}if(edSnapshot().length+rows.length>2500)")
rep("GOLDEN R7.1 · ARRASTRE DIRECTO","GOLDEN R7.2 · CAMINOS Y RIELES")
f.write_text(s);h=p/'index.html';s=h.read_text()
rep('EDITOR DE MUNDOS · GOLDEN R7.1','EDITOR DE MUNDOS · GOLDEN R7.2')
rep('<option value="native">Unsung original</option>','<option value="infra-roads">Caminos y pisos</option><option value="infra-rails">Rieles de tren</option><option value="infra-structure">Estructura modular</option><option value="native">Unsung original</option>')
h.write_text(s)
m=p/'RELEASE-MANIFEST.json';j=json.loads(m.read_text());j['release']='GOLDEN R7.2 INFRASTRUCTURE'
for n in ['game.js','index.html']:j['files'][n]=hashlib.sha256((p/n).read_bytes()).hexdigest()
m.write_text(json.dumps(j,ensure_ascii=False,indent=2))
print('R72_INFRASTRUCTURE 10 pieces, original soil/cobble/column functions, new marble/rails')
