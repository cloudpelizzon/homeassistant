/* Signed module is fetched by HA; this public adapter only opens its interface. */
await customElements.whenDefined('cloudpelizzon-panel');
const p=customElements.get('cloudpelizzon-panel').prototype,previous=p.propagateHass;
let loaded=false,flight=null,last=0;
async function ensure(host){
 if(loaded||flight||!host._hass?.user?.is_admin||Date.now()-last<15000)return;
 last=Date.now();flight=(async()=>{try{const s=await host._hass.callWS({type:'cloudpelizzon/private_modules/status',sku:'CP-ALEXA'});if(!s.installed)return;await import('/api/cloudpelizzon/alexa/assets/bootstrap-install2.js?v=0.5.3');loaded=true;}catch{}finally{flight=null;}})();await flight;
}
p.propagateHass=function(...args){const result=previous.apply(this,args);ensure(this);return result;};
let visited=0;function scan(n){if(!n||++visited>20000)return;if(n.localName==='cloudpelizzon-panel')ensure(n);if(n.shadowRoot)scan(n.shadowRoot);for(const c of n.children||[])scan(c);}scan(document);
