import {chromium} from 'playwright';import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await browser.newPage({viewport:{width:1280,height:800}}),errors=[],missing=[];
p.on('pageerror',e=>errors.push(String(e)));p.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('/favicon.ico'))missing.push(r.url())});
try{
 await p.goto('http://127.0.0.1:4175/HIGHFLY-GOLDEN-EDITOR/?world=clean',{waitUntil:'domcontentloaded',timeout:120000});
 await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});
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
 await p.locator('#edSave').click();await p.reload({waitUntil:'domcontentloaded',timeout:120000});await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});assert.deepEqual(await p.evaluate(()=>window.__p06.metrics().records[0]),rotated);
 assert.deepEqual(errors,[]);assert.deepEqual(missing,[]);await p.screenshot({path:'r7-ui-clean.png'});console.log('R7_UI_PASS',JSON.stringify({card,moved,rotated,errors,missing}));
}finally{console.log('R7_UI_ERRORS',JSON.stringify({errors,missing}));await browser.close()}
