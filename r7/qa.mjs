import {chromium} from 'playwright';import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await browser.newPage({viewport:{width:1280,height:800}}),errors=[],missing=[];
p.on('pageerror',e=>errors.push(String(e)));p.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('/favicon.ico'))missing.push(r.url())});
try{
 await p.goto('http://127.0.0.1:4175/HIGHFLY-GOLDEN-EDITOR/?world=clean',{waitUntil:'domcontentloaded',timeout:120000});
 await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});
 await p.locator('#r74Snap').click();assert.equal(await p.evaluate(()=>window.__p06.alignment().on),false);
 await p.locator('#edItems img.loaded').first().waitFor({timeout:120000});
 let card=await p.locator('#edItems button').first().evaluate(b=>({button:b.getBoundingClientRect().height,im:b.querySelector('img').getBoundingClientRect().height,label:b.querySelector('span').getBoundingClientRect().height,natural:b.querySelector('img').naturalWidth}));assert.ok(card.button>=card.im+card.label);assert.equal(card.natural,288);
 for(let id of ['edLeft','edUp','edRight','edDown','edFocus2','p06Left','p06Right'])assert.equal(await p.locator('#'+id).count(),0);
 await p.locator('#edMenu2').click();assert.equal(await p.locator('#edPanel').isVisible(),false);await p.locator('#edMenu2').click();assert.equal(await p.locator('#edPanel').isVisible(),true);
 await p.locator('#edKind').selectOption('piece');await p.locator('#edSearch').fill('kenney-castle/wall');
 await p.locator('#edItems button').filter({has:p.locator('img[data-key="piece:kenney-castle/wall"]')}).click();
 const points=await p.evaluate(()=>{let out=[];for(let y=290;y<590;y+=20)for(let x=400;x<850;x+=20){let a=window.__p06.probe(x,y);if(a&&a.h>.5&&Math.abs(a.x)<500&&Math.abs(a.z)<500)out.push({x,y})}return out});assert.ok(points.length>=2);
 let a=points[0],b=points.find(q=>Math.abs(q.x-a.x)>35&&Math.hypot(q.x-a.x,q.y-a.y)>35);assert.ok(b);
 await p.mouse.move(a.x,a.y);await p.waitForFunction(()=>window.__p06.ui().ghost&&window.__p06.ui().ghostMeshes>0,{},{timeout:60000});
 await p.mouse.click(a.x,a.y);await p.waitForFunction(()=>!window.__p06.metrics().busy&&window.__p06.metrics().records.length===1,{},{timeout:120000});
 await p.locator('#edMove').click();await p.mouse.move(b.x,b.y);let before=await p.evaluate(()=>window.__p06.ui());assert.equal(before.mode,'move');assert.ok(before.ghost);assert.ok(before.opacity<1);assert.notEqual(before.ghostX,before.record.x);
 await p.keyboard.press('Escape');assert.equal(await p.evaluate(()=>window.__p06.ui().ghost),false);assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[0]),before.record);
 await p.locator('#edMove').click();await p.mouse.click(b.x,b.y);let moved=await p.evaluate(()=>window.__p06.metrics().records[0]);assert.notEqual(moved.x,before.record.x);
 await p.locator('#edTurnR').click();let rotated=await p.evaluate(()=>window.__p06.metrics().records[0]);assert.ok(Math.abs(rotated.rot-moved.rot-Math.PI/4)<1e-6);
 await p.locator('#edUndo').click();await p.waitForFunction(()=>!window.__p06.metrics().busy);assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[0]),moved);
 await p.locator('#edRedo').click();await p.waitForFunction(()=>!window.__p06.metrics().busy);assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[0]),rotated);
 // Place a complete Guildhall house and drag it directly.
 await p.locator('#edKind').selectOption('prefab');await p.locator('#edSearch').fill('');
 await p.locator('#edItems button').filter({hasText:/Casa/i}).first().click();
 let spot=points.find(q=>Math.abs(q.x-b.x)>100);assert.ok(spot);
 await p.mouse.move(spot.x,spot.y);await p.waitForFunction(()=>window.__p06.ui().ghost,{},{timeout:60000});
 await p.mouse.click(spot.x,spot.y);await p.waitForFunction(()=>!window.__p06.metrics().busy&&window.__p06.metrics().records.length===2,{},{timeout:120000});
 await p.keyboard.press('Escape');
 let original=await p.evaluate(()=>window.__p06.metrics().records[1]);assert.equal(original.kind,'prefab');
 let hit=await p.evaluate(({spot,id})=>{for(let dy=-100;dy<=30;dy+=4)for(let dx=-55;dx<=55;dx+=4){let x=spot.x+dx,y=spot.y+dy;if(window.__p06.hitAt(x,y)===id&&window.__p06.probe(x,y))return {x,y}}return null},{spot,id:original.id});assert.ok(hit,'Placed house must be pickable');
 await p.mouse.click(hit.x,hit.y);assert.equal(await p.evaluate(()=>window.__p06.ui().selected),original.id);
 await p.mouse.move(hit.x,hit.y);await p.mouse.down();await p.mouse.move(hit.x+35,hit.y,{steps:6});
 let drag=await p.evaluate(()=>window.__p06.ui());assert.ok(drag.ghost&&drag.ghostMeshes>0&&drag.opacity<1);
 await p.keyboard.press('Escape');await p.mouse.up();assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[1]),original);
 await p.mouse.move(hit.x,hit.y);await p.mouse.down();await p.mouse.move(hit.x+35,hit.y,{steps:6});await p.mouse.up();
 let houseMoved=await p.evaluate(()=>window.__p06.metrics().records[1]);assert.ok(Math.hypot(houseMoved.x-original.x,houseMoved.z-original.z)>.5);assert.equal(houseMoved.rot,original.rot);assert.equal(houseMoved.scale,original.scale);
 await p.locator('#edUndo').click();await p.waitForFunction(()=>!window.__p06.metrics().busy);assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[1]),original);
 await p.locator('#edRedo').click();await p.waitForFunction(()=>!window.__p06.metrics().busy);assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[1]),houseMoved);
 console.log('R71_DIRECT_DRAG_PASS',JSON.stringify({original,houseMoved}));
 await p.locator('#edSave').click();await p.reload({waitUntil:'domcontentloaded',timeout:120000});await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[0]),rotated);
 assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[1]),houseMoved);
 const infraIds=['infra-soil-8','infra-cobble-8','infra-marble-8','infra-rail-8','infra-column-4'];let created=[];
 for(const [i,id] of infraIds.entries()){
  await p.locator('#edKind').selectOption(i<3?'infra-roads':i===3?'infra-rails':'infra-structure');
  await p.locator('#edSearch').fill(id);let item=p.locator('#edItems button').first();await item.locator('img.loaded').waitFor({timeout:120000});await item.click();
  let ok=await p.evaluate(({i})=>window.__p06.place(-300+i*18,-145),{i});assert.equal(ok,true,id);
  let rows=await p.evaluate(()=>window.__p06.metrics().records);assert.equal(rows.at(-1).name,id);assert.equal(rows.at(-1).kind,'infra');created.push(rows.at(-1));
 }
 await p.evaluate(()=>window.__p06.select('infra-soil-8'));assert.equal(await p.evaluate(()=>window.__p06.chain(-300,-120,-280,-120)),true);
 let saved=await p.evaluate(()=>window.__p06.metrics().records);assert.equal(saved.filter(x=>x.name==='infra-soil-8').length,4);
 let exported=await p.evaluate(()=>window.__p06.transfer());assert.ok(exported.records.some(x=>x.name==='infra-rail-8'));
 await p.reload({waitUntil:'domcontentloaded',timeout:120000});await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records),saved);
 // Use the actual mouse, not a direct chain API call, for both original paths.
 if(await p.evaluate(()=>window.__p06.alignment().on))await p.locator('#r74Snap').click();
 for(const [button,id,l,width] of [['infraQuickSoil','infra-soil-8',8,4],['infraQuickCobble','infra-cobble-16',16,7.36]]){
  await p.locator('#'+button).click();assert.equal(await p.locator('#edKind').inputValue(),'infra-original-roads');
  await p.locator('img[data-key="infra:'+id+'"]').waitFor({timeout:60000});
  const span=await p.evaluate(({l,width})=>{const api=window.__p06;for(let y=290;y<570;y+=15)for(let x=430;x<810;x+=15)for(let dx of [45,60,80]){let a=api.probe(x,y),b=api.probe(x+dx,y);if(!a||!b)continue;let d=Math.hypot(b.x-a.x,b.z-a.z),n=Math.ceil(d/l);if(n<2||n>8)continue;let ang=Math.atan2(b.z-a.z,b.x-a.x),ok=true;for(let i=0;i<=n*l;i+=.5)for(let j of [-width/2,0,width/2]){let wx=a.x+i*Math.cos(ang)-j*Math.sin(ang),wz=a.z+i*Math.sin(ang)+j*Math.cos(ang);if(Math.abs(wx)>=538||Math.abs(wz)>=538||api.height(wx,wz)<.2)ok=false}if(ok)return {x,y,dx,n}}return null},{l,width});assert.ok(span,'Dry drag span for '+id);
  let before=await p.evaluate(id=>window.__p06.metrics().records.filter(r=>r.name===id).length,id);
  await p.mouse.move(span.x,span.y);await p.mouse.down();await p.mouse.move(span.x+span.dx,span.y,{steps:10});await p.mouse.up();
  await p.waitForFunction(({id,before,n})=>!window.__p06.metrics().busy&&window.__p06.metrics().records.filter(r=>r.name===id).length===before+n,{id,before,n:span.n},{timeout:120000});
  console.log('R73_MOUSE_CHAIN',id,span.n);
 }
 const roadSaved=await p.evaluate(()=>window.__p06.metrics().records);
 await p.reload({waitUntil:'domcontentloaded',timeout:120000});await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records),roadSaved);
 // Check exact grid edge matching and a fixed radial center.
 await p.locator('#r74Snap').click(); // fresh reload defaults to ON, turn OFF for reference placement
 assert.equal(await p.evaluate(()=>window.__p06.alignment().on),false);
 await p.evaluate(()=>window.__p06.select('infra-marble-8'));assert.equal(await p.evaluate(()=>window.__p06.place(-250,-90)),true);
 await p.keyboard.press('Escape');await p.locator('#r74Snap').click();
 let snap=await p.evaluate(()=>window.__p06.alignPoint(-241.3,-90.4,'infra-marble-8'));
 assert.equal(snap.x,-242);assert.equal(snap.z,-90);assert.equal(snap.rot,0);
 // Place a column as a center reference; select remains after Escape.
 await p.evaluate(()=>window.__p06.select('infra-column-4'));assert.equal(await p.evaluate(()=>window.__p06.place(-215,-95)),true);await p.keyboard.press('Escape');
 await p.locator('#r74Center').click();let center=await p.evaluate(()=>window.__p06.alignment().center);assert.ok(center);assert.ok(Math.abs(center.x+215)<1);
 let diagonals=await p.evaluate(c=>[[1,1],[-1,1],[-1,-1],[1,-1]].map(([x,z])=>window.__p06.alignDrag(c.x,c.z,c.x+x*20,c.z+z*18,'infra-cobble-8')),center);
 for(let d of diagonals){assert.ok(d.radial);assert.ok(Math.abs(Math.abs(d.b.x-d.a.x)-Math.abs(d.b.z-d.a.z))<1e-6)}
 await p.locator('#r74Center').click();assert.equal(await p.evaluate(()=>window.__p06.alignment().center),null);
 console.log('R74_PASS',JSON.stringify({snap,center,diagonals}));
 console.log('R72_PASS',JSON.stringify({placed:created.map(x=>x.name),chain:3,reloaded:saved.length}));
 assert.deepEqual(errors,[]);assert.deepEqual(missing,[]);await p.screenshot({path:'r7-ui-clean.png'});console.log('R7_UI_PASS',JSON.stringify({card,moved,rotated,errors,missing}));
}finally{console.log('R7_UI_ERRORS',JSON.stringify({errors,missing}));await browser.close()}
