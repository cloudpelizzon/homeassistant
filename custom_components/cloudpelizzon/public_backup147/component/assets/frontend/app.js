import './license-link800.js?v=8.0.0';
import {orderBackupCatalog} from './backup-order.js?v=0.14.7';
import {renderConsole} from './console.js?v=0.14.7';
class CPBackupHomolog extends HTMLElement {
 constructor(){super();this.attachShadow({mode:'open'});this.page='dashboard';this.sidebarCollapsed=false;try{this.sidebarCollapsed=localStorage.getItem('cp-backup.sidebar-collapsed')==='true';}catch{}this.data=null;this.csrf=null;this.loaded=false;this._renderConsole=renderConsole;this.uiBuild='0.14.7';this.filters={backups:{},reports:{}};this.drawer=null;this.motionPaused=globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches||false;try{this.motionPaused=this.motionPaused||localStorage.getItem('cp-backup.motion-paused')==='true';}catch{}}
 set hass(h){this._hass=h;if(this.isConnected&&!this.loaded)this.load();}
 connectedCallback(){this.checkUIBuild();if(!this._buildTimer)this._buildTimer=setInterval(()=>this.checkUIBuild(),60000);if(!this.loaded&&!location.pathname.startsWith('/cp-backup-'))this.load();if(!this._refreshTimer)this._refreshTimer=setInterval(()=>{if(this.loaded&&!['settings','restore'].includes(this.page)&&!this.drawer&&!document.hidden)this.load();},60000);}
 disconnectedCallback(){clearInterval(this._buildTimer);this._buildTimer=null;this._flowObserver?.disconnect();clearInterval(this._refreshTimer);this._refreshTimer=null;}
 async request(action,args={}){if(this._hass)return this._hass.callWS({type:'cloudpelizzon_backup/action',action,args});if(action==='snapshot'){const r=await fetch('/api/snapshot');if(!r.ok)throw Error('Falha ao ler catálogo');const d=await r.json();this.csrf=d.csrf;return d;}const r=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-CP-Token':this.csrf},body:JSON.stringify({action,args})});const d=await r.json();if(!r.ok)throw Error(d.error||'Falha na operação');return d;}
 async load(){if(this._loading)return;this._loading=true;try{this.data=await this.request('snapshot');this.data.catalog=orderBackupCatalog(this.data.catalog);this.loaded=true;this.render();}catch(e){if(this.loaded)this.message('Não foi possível atualizar o catálogo: '+e.message);else this.shadowRoot.textContent='CP-Backup: '+e.message;}finally{this._loading=false;}}
 esc(v){return String(v??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
 size(n){return n==null?'Não informado':new Intl.NumberFormat('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2}).format(n/1e9)+' GB';}
 when(v){if(!v)return 'Não informado pelo HA';const d=new Date(v);return Number.isNaN(d.valueOf())?'Data não informada':new Intl.DateTimeFormat('pt-BR',{dateStyle:'short',timeStyle:'medium',timeZone:'America/Sao_Paulo'}).format(d);}
 async checkUIBuild(){if(this._checkingBuild)return;this._checkingBuild=true;try{const r=await fetch(new URL('./build.json',import.meta.url),{cache:'no-store'});if(!r.ok)return;const b=await r.json();if(!/^\d+\.\d+\.\d+$/.test(b.version)||b.version===this.uiBuild)return;if(['settings','restore'].includes(this.page)||this.drawer)return;const next=await import(new URL('./console.js?v='+b.version,import.meta.url).href);this._renderConsole=next.renderConsole;this.uiBuild=b.version;if(this.loaded)this.render();}catch{/* Keep the currently working interface on a failed update. */}finally{this._checkingBuild=false;}}
 render(){this._renderConsole(this);}
 message(text){const el=this.shadowRoot.querySelector('#console-message');if(el)el.textContent=text;}
}
if(!customElements.get('cp-backup-homolog-v091'))customElements.define('cp-backup-homolog-v091',CPBackupHomolog);
// A config-entry reload can keep an older panel registration in memory until
// the next Core start. Serve that registration with the current implementation.
if(!customElements.get('cp-backup-homolog-v090'))customElements.define('cp-backup-homolog-v090',class extends CPBackupHomolog {});

// Fresh panel identity isolates the UI from an already registered browser class.
if(!customElements.get('cp-backup-homolog-v0130'))customElements.define('cp-backup-homolog-v0130',class extends CPBackupHomolog {});

if(!customElements.get('cp-backup-homolog-v0140'))customElements.define('cp-backup-homolog-v0140',class extends CPBackupHomolog {});

if(!customElements.get('cloudpelizzon-backup-v0140'))customElements.define('cloudpelizzon-backup-v0140',class extends CPBackupHomolog {
 set hass(value){if(location.pathname==='/cloudpelizzon-backup'){this._hass=value;if(this._platform803)this._platform803.hass=value;}else super.hass=value;}
 connectedCallback(){
  if(location.pathname!=='/cloudpelizzon-backup'){super.connectedCallback();return;}
  this.shadowRoot.innerHTML='<style>:host{display:block;width:100%;min-height:100vh}</style><p role="status">Abrindo a plataforma CloudPelizzon…</p>';
  import('/cloudpelizzon/frontend/panel.js?v=platform803').then(()=>{
   if(!this.isConnected)return;const shell=document.createElement('cloudpelizzon-panel');shell.hass=this._hass;this._platform803=shell;this.shadowRoot.replaceChildren(shell);shell.openBackup803();
  }).catch(()=>{this.shadowRoot.innerHTML='<p role="alert">Não foi possível carregar a plataforma. <a href="/cloudpelizzon">Voltar ao CloudPelizzon</a></p>';});
 }
});
