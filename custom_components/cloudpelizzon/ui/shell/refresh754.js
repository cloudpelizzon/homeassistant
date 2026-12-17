/* CP_UI_REFRESH_20261122: safe, same-origin version updates for open tabs. */
(()=>{
 const version="lighting344-2027bd1aaacc67cc";
 const endpoint='/cloudpelizzon/frontend/ui-version.json';
 const expectedAssets={"/cloudpelizzon/frontend/optional-modules.js":"2027bd1aaacc67cc9d8a20bc69210cfa684e4f3e617ba65fb929acebae2953e7","/cloudpelizzon-maintenance/frontend/panel.js":"a5184d8bf8493605a7aecf46de6ccf9f5291586a6fdf9a49ba1576a8298bae55","/cloudpelizzon-maintenance/frontend/legacy-v311-core.js":"7972ace6c079721bc638eae2133d2bccc3127f56f5df8574ef606958b21906a0","/cloudpelizzon-maintenance/frontend/maintenance-v311.css":"be761b2a5068ec0f73bf2d71b7517b1f22bda4882ce6c30728d116ca0b9ea261","/cloudpelizzon-inventory/frontend/panel.js":"cf0f756d1d6debaadb93ede1b854b923a5fded5aa7d71043fc0189661e6da774"};
 document.documentElement.dataset.cpUiVersion=version;
 const key='cp-ui-refreshed-version';
 const attemptKey='cp-ui-refresh-attempt';
 let checking=false,lastInteraction=Date.now(),pendingVersion=null;
 const edited=new Set();
 const roots=new WeakSet();
 const value=el=>el.type==='checkbox'||el.type==='radio'?String(el.checked):el.type==='file'?String(el.files?.length||0):String(el.value??'');
 const initial=el=>el.type==='checkbox'||el.type==='radio'?String(el.defaultChecked):el.type==='file'?'0':el.tagName==='SELECT'?String([...el.options].find(o=>o.defaultSelected)?.value??el.options[0]?.value??''):String(el.defaultValue??'');
 const track=e=>{
  const el=e.composedPath().find(n=>n instanceof HTMLInputElement||n instanceof HTMLSelectElement||n instanceof HTMLTextAreaElement);
  if(!el||el.type==='search'||el.closest('.header-search'))return;
  if(value(el)!==initial(el))edited.add(el);else edited.delete(el);
  lastInteraction=Date.now();
 };
 document.addEventListener('input',track,true);
 document.addEventListener('change',track,true);
 document.addEventListener('pointerdown',()=>{lastInteraction=Date.now()},true);
 document.addEventListener('keydown',()=>{lastInteraction=Date.now()},true);
 function busy(root=document){
  if(!roots.has(root)){root.addEventListener('input',track,true);root.addEventListener('change',track,true);roots.add(root)}
  const active=root.activeElement;
  if(active?.matches?.('input,textarea,select'))return true;
  for(const el of root.querySelectorAll('*')){
   if(el.matches('.view.active')&&el.id.startsWith('view-')&&el.id!=='view-core')return true; // Any active module is work; defer reloads until explicit exit.
   if(el.matches('.overlay,.modal.show,dialog[open],[role="dialog"]')&&el.getBoundingClientRect().width>0&&getComputedStyle(el).visibility!=='hidden')return true;
   if(el.shadowRoot&&busy(el.shadowRoot))return true;
  }
  return false;
 }
 async function check(){
  if(checking||document.visibilityState!=='visible'||location.pathname!=='/cloudpelizzon')return;
  checking=true;
  try{
   const response=await fetch(endpoint,{cache:'no-store',credentials:'same-origin',headers:{'Cache-Control':'no-cache'}});
   if(!response.ok)return;
   const manifest=await response.json();
   if(manifest.schema!=='cloudpelizzon.ui-version.v1'||typeof manifest.revision!=='string'||!/^[-a-zA-Z0-9_.:]{1,128}$/.test(manifest.revision))return;
   if(busy()){document.documentElement.dataset.cpUiRefresh='deferred-active-view';return;}
   const changed=await Promise.all(Object.entries(expectedAssets).map(async([path,expectedHash])=>{
    const result=await fetch(path,{cache:'no-store',credentials:'same-origin'});
    if(!result.ok)throw Error('version_unavailable');
    const bytes=await result.arrayBuffer();
    const current=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(n=>n.toString(16).padStart(2,'0')).join('');
    return current===expectedHash?'':path+':'+current;
   }));
   const signature=changed.filter(Boolean).join('|');
   const assetVersion=signature?'assets-'+Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(signature)))).map(n=>n.toString(16).padStart(2,'0')).join('').slice(0,16):null;
   const core=customElements.get('cloudpelizzon-maintenance-v311-core');
   const runtimeOld=Boolean(core&&!String(core.prototype.openFinanceEntry).includes('entrySavings'));
   let attempt=null;try{attempt=JSON.parse(sessionStorage.getItem(attemptKey)||'null')}catch(_){}
   // A downloaded response is not proof that the running module was replaced.
   if(attempt&&core&&!runtimeOld){
    sessionStorage.setItem(key,attempt.version);sessionStorage.removeItem(attemptKey);
    document.documentElement.dataset.cpUiRefresh='confirmed';attempt=null;
   }
   pendingVersion=assetVersion?(manifest.revision+':'+assetVersion):((manifest.revision===version?null:manifest.revision)||(runtimeOld?'runtime-'+manifest.revision:null));
   if(!pendingVersion)return;
   if(sessionStorage.getItem(key)===pendingVersion&&!runtimeOld)return;
   if(attempt?.version===pendingVersion){
    if(!core)return; // lazy module: wait for an observable runtime before retrying
    if(attempt.count>=2){document.documentElement.dataset.cpUiRefresh='retry-limit';return;}
    if(Date.now()-attempt.at<60000)return;
   }

   for(const el of edited)if(!el.isConnected||value(el)===initial(el))edited.delete(el);
   if(edited.size||Date.now()-lastInteraction<30000||busy())return;
   // Refresh the HTTP cache for HA's registered module URL before reopening it.
   const watched=new Set([...Object.keys(expectedAssets),'/cloudpelizzon/frontend/panel.js','/cloudpelizzon/frontend/refresh754.js']);
   const urls=new Set([import.meta.url,...performance.getEntriesByType('resource').map(entry=>entry.name).filter(name=>{
    const url=new URL(name,location.href);return url.origin===location.origin&&watched.has(url.pathname);
   })]);
   for(const script of document.querySelectorAll('script[src]')){
    const url=new URL(script.src,location.href);if(url.origin===location.origin&&watched.has(url.pathname))urls.add(url.href);
   }
   // Evict only script responses belonging to these modules, preserving all site data.
   if('caches' in window){for(const name of await caches.keys()){
    const cache=await caches.open(name);for(const request of await cache.keys()){
     const url=new URL(request.url);if(url.origin===location.origin&&watched.has(url.pathname))await cache.delete(request);
    }
   }}
   await Promise.all([...urls].map(async url=>{
    const resource=await fetch(url,{cache:'reload',credentials:'same-origin'});
    if(!resource.ok)throw Error('refresh_unavailable');
    await resource.arrayBuffer();
   }));
   sessionStorage.removeItem(key);
   sessionStorage.setItem(attemptKey,JSON.stringify({version:pendingVersion,count:attempt?.version===pendingVersion?(attempt.count||0)+1:1,at:Date.now()}));
   document.documentElement.dataset.cpUiRefresh='pending-confirmation';
   location.reload();
  }catch(_){/* Unavailable version service must never interrupt the panel. */}
  finally{checking=false}
 }
 setInterval(check,60000);
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')check()});
 check();
})();
