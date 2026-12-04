import {chromium} from 'playwright';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';
const original=JSON.parse(fs.readFileSync('site/master-plan.json')),sym=JSON.parse(fs.readFileSync('site/arvelia-symmetry.json'));
assert.equal(sym.audit.originalSHA256,crypto.createHash('sha256').update(fs.readFileSync('site/master-plan.json')).digest('hex'));
assert.deepEqual(original.lots.map(x=>[x.name,x.sector,x.scale]),sym.lots.map(x=>[x.name,x.sector,x.scale]));assert.deepEqual(original.shops,sym.shops);assert.equal(sym.audit.radialSpokes,16);assert.equal(sym.access.length,328);
const b=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
try{
 await p.goto('http://127.0.0.1:4175/HIGHFLY-GOLDEN-EDITOR/?world=symmetry',{waitUntil:'domcontentloaded',timeout:120000});
 await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});let d=await p.evaluate(()=>window.__p06.symmetry());assert.equal(d.active,true);assert.equal(d.editor,true);assert.equal(d.lotCount,328);assert.equal(d.shops,51);assert.equal(d.curves,2);assert.equal(d.storageKey,'highfly-arvelia-p06-symmetry-v1');assert.equal(d.interior,false);assert.ok(d.signs>25);assert.deepEqual(d.modelErrors,[]);assert.deepEqual(errors,[]);
 await p.locator('#edSave').click();await p.screenshot({path:'r9-arvelia-symmetry.png',timeout:120000});let stores=await p.evaluate(()=>Object.keys(localStorage));assert.ok(stores.includes(d.storageKey));assert.ok(!stores.includes('highfly-arvelia-p06-arvelia'));
 console.log('R9_SYMMETRY_PASS',JSON.stringify(d));
}finally{console.log('R9_ERRORS',JSON.stringify(errors));await b.close()}
