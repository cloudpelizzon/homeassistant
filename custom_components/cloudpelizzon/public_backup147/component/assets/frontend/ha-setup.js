import {connectionSetupHTML,bindConnectionSetup} from './connection-setup.js?v=0.14.7';
export function retentionText(rule){
 if(!rule)return 'Não disponível na fonte';
 if(rule.description)return rule.description;
 const parts=[];if(rule.copies!=null)parts.push(`${rule.copies} ${rule.copies===1?'cópia':'cópias'}`);if(rule.days!=null)parts.push(`${rule.days} dias de idade`);
 return parts.length?parts.join(' · '):'Sem limite automático';
}
export function setupHTML(host){return connectionSetupHTML(host)+nativeSetupHTML(host);}
function nativeSetupHTML(host){
 const E=v=>host.esc(v),source=host.haDiscovery||host.data.ha_source;
 return `<div class="cp-wizard"><span class="cp-step-label">CONFIGURAÇÃO · HOME ASSISTANT</span><h2>Encontre seus backups. Escolha os destinos.</h2><p>O CP-Backup usa a conexão desta instalação do HA. Não é preciso informar IP, senha ou token.</p><ol class="cp-steps"><li><b>1 · Encontrar</b><span>Consultar os backups e agentes cadastrados no HA.</span></li><li><b>2 · Vincular</b><span>Selecionar os destinos para acompanhar no módulo.</span></li><li><b>3 · Acompanhar</b><span>Atualização automática a cada 5 minutos.</span></li></ol><button class="cp-button primary" id="ha-discover" ${host._hass?'':'disabled'}>Encontrar backups deste HA</button><p id="ha-discovery-status" role="status"></p>
 ${source?`<form id="ha-link"><div class="cp-link-heading"><h3>Destinos encontrados neste HA</h3><button class="cp-button primary" type="submit">Salvar alterações</button></div><p>Marcar ou desmarcar altera o acompanhamento somente após salvar. Os backups, a agenda e a retenção do HA são preservados.</p><p class="cp-setup-feedback" role="status" aria-live="polite">${E(host._haSetupStatus||'Configuração carregada. Revise os destinos e salve as alterações.')}</p>${source.agents.map(a=>agentChoice(host,source,a)).join('')||'<p>Nenhum agente disponível. Configure um destino em Configurações → Sistema → Backups no HA.</p>'}${source.agents.length?'<div class="cp-setup-actions"><span>Salva os destinos selecionados, os nomes e os tipos no CP-Backup.</span><button class="cp-button primary" type="submit">Salvar alterações</button></div>':''}</form><section class="cp-setup-summary"><h3>Agenda lida do HA</h3><p>Próximo backup: <strong>${E(host.when(source.config.next_backup))}</strong></p><p>Último automático concluído: <strong>${E(host.when(source.config.last_completed))}</strong></p><p>Escopo: ${E(source.config.scope.join(' · '))}</p><small>O app Google Drive Backup é descoberto automaticamente neste HA. Somente registros individuais comprovados pelo catálogo do app entram como cópias.</small></section>`:'<p>A busca apresentará os destinos, as cópias e os tamanhos que o próprio HA disponibiliza.</p>'}
 <p><a href="/config/backup" target="_blank" rel="noopener">Abrir configuração nativa de backups do HA ↗</a></p><small>O vínculo não cria, exclui, restaura nem muda a agenda dos backups.</small></div>`;
}
export function bindSetup(host){
 bindConnectionSetup(host);
 const root=host.shadowRoot,search=root.querySelector('#ha-discover');
 if(search)search.onclick=async()=>{search.disabled=true;root.querySelector('#ha-discovery-status').textContent='Consultando o catálogo deste HA…';try{host.haDiscovery=await host.request('inspect_ha');await host.load();host.message('Busca concluída. Revise os destinos e confirme o vínculo.');}catch(e){host.message(e.message);search.disabled=false;}};
 const form=root.querySelector('#ha-link');if(form){const dirty=()=>{host._haSetupStatus='Alterações não salvas. Clique em Salvar alterações para confirmar.';const status=form.querySelector('.cp-setup-feedback');if(status)status.textContent='Alterações não salvas. Clique em Salvar alterações para confirmar.';};form.addEventListener('input',dirty);form.addEventListener('change',dirty);}if(form)form.onsubmit=async e=>{
 e.preventDefault();const fields=new FormData(form),ids=fields.getAll('agent');
 if(!ids.length){host.message('Selecione ao menos um destino.');return;}
 if(host._haSetupSaving)return;host._haSetupSaving=true;const controls=[...form.querySelectorAll('input,select,button')],beforeDisabled=controls.map(x=>x.disabled);controls.forEach(x=>x.disabled=true);const status=form.querySelector('.cp-setup-feedback');if(status)status.textContent='Salvando alterações...';
 try{
  host.haDiscovery=await host.request('link_ha',{agent_ids:ids});
  const snapshot=await host.request('snapshot');
  for(const id of ids){const old=snapshot.catalog.destinations.find(d=>d.agent_id===id);if(!old)continue;
   const alias=String(fields.get('alias:'+id)||old.name).trim().slice(0,80),kind=String(fields.get('kind:'+id)||'nas');
   await host.request('save',{kind:'destinations',record:{...old,display_name:alias,device_kind:kind},expected_revision:old.revision});
  }
  host._haSetupStatus='Alterações salvas. Os destinos selecionados já estão vinculados ao CP-Backup.';host.haDiscovery=null;await host.load();host.message('Alterações salvas. Somente os destinos selecionados serão acompanhados; backups e agendas preservados.');
 }catch(e){host.message('Não foi possível concluir o salvamento: '+e.message);if(status)status.textContent='Falha ao salvar. Revise a mensagem e tente novamente.';}finally{host._haSetupSaving=false;controls.forEach((x,i)=>x.disabled=beforeDisabled[i]);}
 };

}

function agentChoice(host,source,a){
 const E=v=>host.esc(v),d=host.data.catalog.destinations.find(d=>d.agent_id===a.agent_id)||{};
 const kind=d.device_kind||(a.local?'local':a.cloud?'cloud':'nas');
 return `<div class="cp-agent-choice"><input type="checkbox" name="agent" aria-label="Vincular ${E(a.name)}" value="${E(a.agent_id)}" ${source.selected==null||source.selected.includes(a.agent_id)?'checked':''}><span><strong>${E(a.name)}</strong><small>${a.error?'Indisponível':a.provider_kind==='google_drive_addon'?'Conector do app Google Drive':'Disponível no HA'} · ${a.error?'quantidade não confirmada':(a.copies??0)+' cópias'} · ${E(host.size(a.stored_bytes))}</small><small>${E(a.health_message||'')}</small><small>${E(a.path||'')} ${a.server?' · '+E(a.server):''}</small><small>Retenção: ${E(retentionText(a.retention))} · ${a.scheduled?'Na agenda nativa':'Fora da agenda nativa'}</small><label>Nome no painel<input name="alias:${E(a.agent_id)}" maxlength="80" value="${E(d.display_name||a.name)}"></label><label>Tipo do destino<select name="kind:${E(a.agent_id)}">${[['local','Armazenamento local'],['nas','NAS / TrueNAS'],['pbs','PBS / servidor de backup'],['cloud','Nuvem']].map(([k,label])=>`<option value="${k}" ${kind===k?'selected':''}>${label}</option>`).join('')}</select></label></span></div>`;
}
