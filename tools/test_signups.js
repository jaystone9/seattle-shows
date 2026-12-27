// Signup audit (Dec 27, 2026): every city, every page, normal use and failure cases (Kit blocked, slow or
// empty, data or scripts missing, storage off). Kit is replaced by a stand-in; no real signups are made.
// Run from the repo root: python3 -m http.server 8123 &  then  node tools/test_signups.js
const {chromium}=require('/opt/npm-tools/node_modules/playwright');
const U={seattle:'df7a587439',chicago:'7566191bc8','new-york':'ddf61cfd65'}, OLD={seattle:'1ad07685-795d-445f-b8cf-49ca5bfdadd5',chicago:'6f1e11ac-c4f2-4bf8-8769-bdf4b88650d1'};
const stub=(uid,delay=0)=>`(()=>{const s=document.currentScript||document.querySelector('script[data-uid="${uid}"]');setTimeout(()=>{const f=document.createElement('form');f.className='formkit-form';f.dataset.uid='${uid}';f.innerHTML='<input name=e><button type=button>Subscribe</button>';f.querySelector('button').onclick=()=>{f.innerHTML='<div class="formkit-alert-success">ok</div>'};s.parentNode.insertBefore(f,s)},${delay})})()`;
let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log((c?'PASS ':'FAIL ')+n+(c?'':' '+x))};
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
async function open(path,o={}){const c=await b.newContext({viewport:{width:375,height:800},javaScriptEnabled:!o.nojs});const p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(e.message));
 if(o.init)await p.addInitScript(o.init);
 await p.route('**/*',r=>{const u=r.request().url();if(u.startsWith('http://localhost')){if(o.nodata&&/data\/.*json/.test(u))return r.abort();if(o.nocommon&&/common\.js/.test(u))return r.abort();return r.continue()}
  const m=u.match(/kit\.com\/([a-z0-9]+)\/index\.js/);if(m){if(o.kit==='block')return r.abort();if(o.kit==='hang')return;if(o.kit==='empty')return r.fulfill({contentType:'text/javascript',body:''});return r.fulfill({contentType:'text/javascript',body:stub(m[1],o.late||0)})}return r.abort()});
 await p.goto('http://localhost:8123'+path,{waitUntil:'domcontentloaded'});await p.waitForTimeout(o.wait||1500);p.done=()=>c.close();return p}
const links=p=>p.$$eval('#newsletter a.nl-direct, [data-signup] a.nl-direct',a=>[...new Set(a.filter(x=>x.offsetParent).map(x=>x.href))]);
for(const c in U){const own='https://2-week-soundcheck.kit.com/'+U[c];let p;
 for(const pg of ['','shows.html','playlists.html','venues.html','contact.html']){p=await open(`/${c}/${pg}`);
  const uids=await p.$$eval('form.formkit-form',f=>f.map(x=>x.dataset.uid));ok(`${c}/${pg||'index'} shows only its own form`,uids.length==1&&uids[0]==U[c],JSON.stringify(uids)+p.errs);
  ok(`${c}/${pg||'index'} no shows button before signing up`,!(await p.$('.nl-next')));
  await p.click('form.formkit-form button');await p.waitForTimeout(200);ok(`${c}/${pg||'index'} shows button after signing up`,(await p.$$('.nl-next')).length==1&&await p.isVisible('.nl-next')&&await p.getAttribute('.nl-next','href')==(pg?'./':'#picks'));
  if(!pg){await (await p.$('#newsletter')).screenshot({path:`/tmp/next-${c}.png`});await p.click('.nl-next');await p.waitForTimeout(900);const y=await p.$eval('#picks',e=>e.getBoundingClientRect().top);ok(`${c} shows button lands on the shows`,Math.abs(y)<60,y);await p.screenshot({path:`/tmp/land-${c}.png`})}
  const k=await p.evaluate(()=>Object.keys(localStorage).filter(k=>/sc_(kit|bhv)/.test(k)).map(k=>k+'='+localStorage[k]));ok(`${c}/${pg||'index'} signup remembered for this city only`,k.length==1&&k[0]==`sc_kit_${U[c]}=c`,k);
  if(!pg){await p.goto('http://localhost:8123/'+c+'/');await p.waitForTimeout(1200);ok(`${c} returning reader still gets a sign-up-again link`,(await links(p)).join()==own,await links(p));
   for(const d in U)if(d!=c){await p.goto('http://localhost:8123/'+d+'/');await p.waitForTimeout(1200);ok(`  after ${c}, ${d} form still open`,(await p.$$eval('form.formkit-form',f=>f.map(x=>x.dataset.uid))).join()==U[d])}}
  await p.done()}
 p=await open(`/${c}/`,{kit:'block'});ok(`${c} blocked script -> own link + email`,(await links(p)).join()==own&&await p.isVisible('[data-nl-mail]'),await links(p));console.log('   ',decodeURIComponent(await p.getAttribute('[data-nl-mail]','href')));if(c=='chicago'){await (await p.$('#newsletter')).screenshot({path:'/tmp/blocked.png'})}await p.done();
 p=await open(`/${c}/`,{kit:'empty',wait:7500});ok(`${c} script loads but no form -> link`,(await links(p)).join()==own);await p.done();
 p=await open(`/${c}/`,{kit:'hang',wait:7500});ok(`${c} script hangs -> link`,(await links(p)).join()==own);await p.done();
 p=await open(`/${c}/`,{late:7000,wait:9500});ok(`${c} late form replaces link`,(await links(p)).length==0&&await p.$$eval('form.formkit-form',f=>f.length)==1);await p.done();
 p=await open(`/${c}/`,{nodata:1});ok(`${c} show data fails -> link`,(await links(p)).join()==own,await links(p));await p.done();
 p=await open(`/${c}/`,{nocommon:1});ok(`${c} site script fails -> link`,(await links(p)).join()==own);await p.done();
 p=await open(`/${c}/`,{nojs:1});ok(`${c} JavaScript off -> link in page`,(await p.content()).includes(`data-signup><a class="nl-direct" href="${own}"`)||(await p.content()).includes(`data-signup=""><a class="nl-direct" href="${own}"`));await p.done();
 p=await open(`/${c}/`,{init:()=>{Object.defineProperty(window,'localStorage',{get(){throw new Error('denied')}})}});ok(`${c} storage blocked -> form works`,(await p.$$eval('form.formkit-form',f=>f.map(x=>x.dataset.uid))).join()==U[c],p.errs);await p.done();
 if(OLD[c]){p=await open(`/${c}/`,{init:`localStorage.setItem('sc_bhv_${OLD[c]}','1')`});ok(`${c} old beehiiv signup recognised, link offered`,(await links(p)).join()==own);
  await p.goto('http://localhost:8123/'+(c=='seattle'?'chicago':'seattle')+'/');await p.waitForTimeout(1200);await p.done()}
}
let p=await open('/');for(const c in U){await p.click(`button[data-city="${c}"]`);await p.waitForTimeout(400);const v=await p.$$eval('form.formkit-form',f=>f.filter(x=>x.offsetParent).map(x=>x.dataset.uid));ok(`home tab ${c} shows only its own form`,v.join()==U[c],v)}
await p.click('button[data-city="chicago"]');await p.click(`form[data-uid="${U.chicago}"] button`);await p.waitForTimeout(200);const k=await p.evaluate(()=>Object.keys(localStorage).filter(k=>/sc_kit/.test(k)).map(k=>k+'='+localStorage[k]));ok('home Chicago signup remembered for Chicago only',k.join()==`sc_kit_${U.chicago}=c`,k);await p.done();
p=await open('/',{kit:'block'});for(const c in U){await p.click(`button[data-city="${c}"]`);await p.waitForTimeout(400);const v=await p.$$eval('#nl-slots a.nl-direct',a=>a.filter(x=>x.offsetParent).map(x=>x.href));ok(`home ${c} blocked -> own link`,v.join()=='https://2-week-soundcheck.kit.com/'+U[c],v)}await p.done();
p=await open('/',{nocommon:1});ok('home script fails -> 3 city links',(await p.$$('#nl-slots a.nl-direct')).length==3);await p.done();
await b.close();console.log(bad?bad+' FAILED':'ALL PASS');process.exit()})();
