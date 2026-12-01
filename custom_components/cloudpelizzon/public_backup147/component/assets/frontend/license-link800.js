/* Shared activation controls. Authority validates role, customer and license. */
const tags=['cp-backup-pilot-v091','cp-backup-pilot-v090','cp-backup-pilot-v0130','cp-backup-pilot-v0140','cp-backup-pilot-v0142','cp-backup-homolog-v091','cp-backup-homolog-v090','cp-backup-homolog-v0130','cp-backup-homolog-v0140','cloudpelizzon-backup-v0140'];
for(const tag of tags)customElements.whenDefined(tag).then(()=>{
 const p=customElements.get(tag).prototype;if(p._license800)return;p._license800=true;const render=p.render,disconnect=p.disconnectedCallback;
 p.render=function(...args){const result=render.apply(this,args);if(this.page!=='settings'||this.shadowRoot.querySelector('[data-license800]'))return result;
  const section=document.createElement('section');section.dataset.license800='';section.className='panel';section.style.cssText='padding:20px;margin:16px 0;border:1px solid #34556d;border-radius:10px';
  section.innerHTML='<h2>Licen\u00e7a: produ\u00e7\u00e3o e homologa\u00e7\u00e3o</h2><p>Uma licen\u00e7a permite um HA principal e um destino limitado \u00e0 recupera\u00e7\u00e3o. O destino \u00e9 ativado pela produ\u00e7\u00e3o, sem outro Trial. Esta chave \u00e9 diferente do c\u00f3digo de transfer\u00eancia do Restore.</p><button data-link800="challenge">Homolog: gerar chave de ativa\u00e7\u00e3o</button> <button data-link800="authorize">Produ\u00e7\u00e3o: ativar destino</button> <button data-link800="revoke">Revogar destino</button><p role="status" data-feedback800></p>';
  const target=this.shadowRoot.querySelector('main')||this.shadowRoot;target.prepend(section);
  section.querySelectorAll('[data-link800]').forEach(button=>button.onclick=async()=>{button.disabled=true;const feedback=section.querySelector('[data-feedback800]');
   try{await import('/cloudpelizzon-core/frontend/panel.js?v=activation800');const core=customElements.get('cloudpelizzon-core-panel').prototype;
    this.toast=text=>{feedback.textContent=text;};this.recoveryMotor147=core.recoveryMotor147;
    if(!this._hass?.callWS)throw Error('Abra este m\u00f3dulo dentro do Home Assistant autenticado.');
    await core.recoverySetup147.call(this,button.dataset.link800);
   }catch(error){feedback.textContent=error.message||'Atualize a plataforma CloudPelizzon para 8.0.0 e confira a conex\u00e3o.';}finally{button.disabled=false;}
  });return result;
 };
 p.disconnectedCallback=function(...args){clearInterval(this._recoveryLink147);return disconnect?.apply(this,args);};
});
