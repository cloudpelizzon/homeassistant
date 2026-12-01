class CPBackupReceiver147 extends HTMLElement{
 constructor(){super();this.attachShadow({mode:'open'});this.busy=false;}
 set hass(value){this._hass=value;if(this.isConnected&&!this.started)this.load();}
 connectedCallback(){if(this._hass)this.load();}
 disconnectedCallback(){clearInterval(this.timer);}
 async load(){if(this.busy)return;this.busy=true;this.started=true;
  this.shadowRoot.innerHTML=`<style>:host{display:block;background:#0b1421;color:#edf8ff;min-height:100vh;font:15px system-ui}header{display:flex;align-items:center;gap:24px;background:#13263a;padding:18px 24px}header img{width:180px}main{padding:24px}p{color:#b8cddd;line-height:1.6}.status{border:1px solid #306179;border-radius:10px;padding:18px;margin:16px 0;background:#132a3b}button{background:#087f78;color:white;border:1px solid #35b8b0;border-radius:7px;padding:12px 18px;cursor:pointer}iframe{width:100%;height:calc(100vh - 280px);min-height:560px;border:1px solid #365365;border-radius:12px}a{color:#67dcf0}</style><header><img alt="CloudPelizzon" src="${new URL('./assets/cloudpelizzon-official.png',import.meta.url).href}"><strong>CP-Backup · Homologação / Recuperação</strong></header><main><h1>Destino de recuperação</h1><p>Este módulo recebe a autorização da produção. Não utiliza um Trial próprio e não libera um segundo catálogo, integrações ou rotinas de backup.</p><div class="status" role="status">Conferindo a ativação e o motor…</div><div id="frame"></div><p><a href="/cloudpelizzon" target="_blank" rel="noopener">Gerenciar chave de ativação na plataforma</a> · <a href="/hassio/store" target="_blank" rel="noopener">Instalar ou atualizar o motor</a></p></main>`;
  const status=this.shadowRoot.querySelector('.status');
  try{
   const response=await this._hass.callWS({type:'supervisor/api',endpoint:'/addons',method:'get'}),apps=response.addons||response.data?.addons||[];
   const candidates=apps.filter(a=>String(a.slug||'').endsWith('_cp_backup_agent')&&a.state==='started'&&Number(String(a.version||'0.0').split('.')[1])>=2);
   if(candidates.length!==1)throw Error('Ativação do destino preparada. Instale/atualize e inicie uma única instância do CP-Backup Recovery Engine na loja de Apps.');
   const slug=candidates[0].slug,info=await this._hass.callWS({type:'supervisor/ingress/info',slug}),auth=await this._hass.callWS({type:'supervisor/ingress/session',slug});
   const url=new URL(info.ingress_url,location.origin);
   if(url.origin!==location.origin||!url.pathname.startsWith('/api/hassio_ingress/')||typeof auth.session!=='string'||/[;\r\n]/.test(auth.session))throw Error('Não foi possível abrir o ingresso autenticado do motor.');
   document.cookie='ingress_session='+auth.session+'; Path=/; SameSite=Strict'+(location.protocol==='https:'?'; Secure':'');
   const check=await fetch(url.pathname.replace(/\/?$/,'/')+'control/state',{credentials:'same-origin',mode:'same-origin',redirect:'error',cache:'no-store'});
   if(!check.ok||!check.headers.get('content-type')?.includes('application/json'))throw Error('O ingresso não respondeu como motor de recuperação.');
   const state=await check.json();
   if(state.node?.license_role!=='receiver')throw Error('O motor respondeu como principal. Confira a chave de ativação desta homologação antes de continuar.');
   status.textContent=state.node.authorization?.active?'Destino de recuperação ativado pela licença da produção, sem Trial próprio.':'Autorização indisponível ou vencida. A observação continua disponível; novas operações exigem autorização válida da produção.';
   const frame=document.createElement('iframe');frame.title='Restore e verificação do destino limitado';frame.src=url.pathname;this.shadowRoot.querySelector('#frame').appendChild(frame);
   this.timer=setInterval(async()=>{try{await this._hass.callWS({type:'supervisor/ingress/validate_session',session:auth.session});}catch{clearInterval(this.timer);status.textContent='Sessão expirada. Reabra o módulo para se autenticar novamente.';}},60000);
  }catch(error){status.textContent=error.message||'Confira a ativação do destino e o motor de recuperação.';}
  finally{this.busy=false;}
 }
}
if(!customElements.get('cloudpelizzon-backup-receiver147'))customElements.define('cloudpelizzon-backup-receiver147',CPBackupReceiver147);
