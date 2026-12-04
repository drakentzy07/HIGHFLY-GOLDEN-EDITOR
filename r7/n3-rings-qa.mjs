import {chromium} from 'playwright';import assert from 'node:assert/strict';
const b=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
try{
 await p.goto('http://127.0.0.1:4175/HIGHFLY-GOLDEN-EDITOR/?world=n3rings',{waitUntil:'domcontentloaded',timeout:120000});
 await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});
 let d=await p.evaluate(()=>window.__p06.n3rings());assert.equal(d.active,true);assert.equal(d.package,false);assert.equal(d.storageKey,'highfly-arvelia-p06-n3rings-v1');assert.equal(d.records,0);assert.deepEqual(d.reads,{exterior:0,interior:0});assert.deepEqual(errors,[]);
 await p.locator('#n3RingImport').waitFor();await p.screenshot({path:'r10-n3-empty-import.png',timeout:120000});console.log('R10_EMPTY_IMPORT_READY',JSON.stringify(d));
 // No fabricated geometry in production; a private source bundle is required to exercise the full integration.
}finally{console.log('R10_ERRORS',JSON.stringify(errors));await b.close()}
