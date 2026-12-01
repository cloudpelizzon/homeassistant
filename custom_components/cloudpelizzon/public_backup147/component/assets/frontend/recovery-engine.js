async function recoverySlug(host){
 const result=await host._hass.callWS({type:'supervisor/api',endpoint:'/addons',method:'get'});
 const entries=result?.addons||result?.data?.addons||[];
 const candidates=entries.filter(item=>String(item.slug||'').endsWith('_cp_backup_agent')&&item.state==='started');
 if(candidates.length!==1)throw Error('Instale e inicie um único motor CP-Backup neste HA em Configurações → Apps.');
 return candidates[0].slug;
}
export function recoverySource({copy,point,destination,s}){
 if(!copy||!point||!destination)throw Error('Selecione o ponto e a copia de backup antes de abrir o motor.');
 if(!String(destination.agent_id||'').startsWith('hassio.'))throw Error('Esta origem ainda precisa de leitura direta para restore. Escolha uma copia nativa do HA.');
 const source={backup_id:copy.provider_copy_id,agent_id:destination.agent_id,name:point.name,stored_bytes:copy.stored_bytes,sha256:copy.sha256||null,created_at:point.created_at,requested_scope:s?.scope||'complete'};
 if(!source.backup_id||!Number.isSafeInteger(source.stored_bytes)||source.stored_bytes<=0)throw Error('A copia nao possui identidade e tamanho confirmados. Atualize o inventario antes de restaurar.');
 return source;
}
const sessions=new WeakMap();
function setSessionCookie(session){
 if(typeof session!=='string'||!session||/[;\r\n]/.test(session))throw Error('O HA nao retornou uma sessao valida para o motor.');
 document.cookie='ingress_session='+session+'; Path=/; SameSite=Strict'+(location.protocol==='https:'?'; Secure':'');
}
export function closeRecoveryEngine(host){const state=sessions.get(host);if(state)clearInterval(state.timer);sessions.delete(host);delete host._recoveryView;}
export function recoveryFrameHTML(host){const e=v=>host.esc(v),v=host._recoveryView;return `<div class="page-heading"><div><h1>Restore</h1><p class="subtitle">Motor de recuperação dentro do CP-Backup.</p></div><button class="button" type="button" id="recovery-back">Voltar ao assistente</button></div><section class="panel" style="padding:16px"><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:12px"><div><strong>${e(v.source.name)}</strong><p class="note" style="margin:6px 0">Revise destino e conteúdo no motor. Abrir esta tela não inicia uma restauração.</p></div><span data-motor-connection role="status" class="tag">Sessão autenticada</span></div><iframe id="cp-recovery-frame" title="Motor de restore CP-Backup" src="${e(v.url)}" style="display:block;width:100%;height:calc(100dvh - 300px);min-height:520px;border:1px solid #304d65;border-radius:10px;background:#0b1624" referrerpolicy="same-origin"></iframe><p class="note">Ao voltar ao assistente, as execuções já iniciadas continuam no motor.</p></section>`;}
export function bindRecoveryFrame(host){host.shadowRoot.querySelector('#recovery-back')?.addEventListener('click',()=>{closeRecoveryEngine(host);host.render();});}
export async function openRecoveryEngine(host,selection){
 const source=recoverySource(selection);
 if(!host._hass)throw Error('A sessao do Home Assistant nao esta disponivel. Reconecte o painel.');
 let info,auth;
 const SLUG=await recoverySlug(host);
 try{
  info=await host._hass.callWS({type:'supervisor/ingress/info',slug:SLUG});
  if(info.slug!==SLUG||info.state!=='started')throw Error('O motor de restore precisa estar iniciado neste HA.');
  const url=new URL(info.ingress_url,location.origin);
  if(url.origin!==location.origin||!url.pathname.startsWith('/api/hassio_ingress/')||url.search||url.hash)throw Error('O HA nao retornou um endereco interno valido para o motor.');
  auth=await host._hass.callWS({type:'supervisor/ingress/session',slug:SLUG});setSessionCookie(auth.session);
  const check=await fetch(url.pathname.replace(/\/?$/,'/')+'control/state',{credentials:'same-origin',mode:'same-origin',redirect:'error',cache:'no-store',signal:AbortSignal.timeout(15000)});
  if(!check.ok||!check.headers.get('content-type')?.includes('application/json'))throw Error('O ingresso do motor nao respondeu corretamente (HTTP '+check.status+'). Nenhuma restauracao foi solicitada.');
  const ready=await check.json();if(!ready.node?.capabilities?.includes('native_partial_restore'))throw Error('O endereco respondeu com outra pagina, e nao com o motor de restore.');

  try{sessionStorage.setItem('cpbackup.restore.source',JSON.stringify(source));}catch{throw Error('O navegador bloqueou o armazenamento da selecao. Permita o armazenamento deste site.');}
  closeRecoveryEngine(host);host._recoveryView={url:url.pathname,name:info.name,source};
  const state={session:auth.session,timer:null,busy:false};sessions.set(host,state);
  state.timer=setInterval(async()=>{
   if(state.busy||sessions.get(host)!==state)return;state.busy=true;
   try{await host._hass.callWS({type:'supervisor/ingress/validate_session',session:state.session});}
   catch{
    try{const a=await host._hass.callWS({type:'supervisor/ingress/session',slug:SLUG});setSessionCookie(a.session);state.session=a.session;}
    catch{const status=host.shadowRoot.querySelector('[data-motor-connection]');if(status)status.textContent='Aguardando reconexao do HA';}
   }finally{state.busy=false;}
  },60000);
  host.render();
 }catch(error){
  const code=error?.code;if(code==='unauthorized')throw Error('Seu usuario precisa de permissao de administrador do HA para abrir este motor.');
  throw Error(error?.message||'Nao foi possivel abrir o motor de restore.');
 }
}
