import {chromium} from 'playwright';import assert from 'node:assert/strict';
const b=await chromium.launch({headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1440,height:900}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
try{
 await p.goto('http://127.0.0.1:4175/HIGHFLY-GOLDEN-EDITOR/?world=ideal',{waitUntil:'domcontentloaded',timeout:120000});
 await p.waitForFunction(()=>window.__p06?.ready,{},{timeout:600000});
 let d=await p.evaluate(()=>window.__p06.ideal());assert.equal(d.active,true);assert.equal(d.plan.gates,4);assert.ok(d.plan.lots>=65);assert.ok(d.curves>=6);assert.ok(d.signs>=10);assert.equal(d.storageKey,'highfly-arvelia-p06-ideal-v1');assert.equal(d.interior,false);assert.deepEqual(d.modelErrors,[]);assert.deepEqual(errors,[]);
 await p.locator('#idealCat').waitFor();await p.locator('#idealLogo').waitFor();
 await p.screenshot({path:'r8-arvelia-ideal.png',timeout:120000});
 console.log('R8_IDEAL_PASS',JSON.stringify(d));await p.locator('#edToggle').click();await p.waitForTimeout(300);assert.deepEqual(errors,[]);
}finally{console.log('R8_ERRORS',JSON.stringify(errors));await b.close()}
