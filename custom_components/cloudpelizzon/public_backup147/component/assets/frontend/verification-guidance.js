// Actionable guidance derived from actual verification outcomes; no provider writes.
export function verificationGuidance(copy,destination={}){
 const reason=copy.verification_attempt?.message||'A leitura integral desta cópia ainda não foi concluída.';
 const common={reason,confirmation:'Em Destinos, a cópia deve passar a mostrar leitura integral concluída ou SHA-256 conferido. Isso não substitui um teste de restauração.'};
 if(/exclusiva.*Google Drive|prioriza a cópia do HA|remota.*não exposta/i.test(reason))return {...common,category:'drive-remote-source',title:'Validar a cópia remota do Google Drive',summary:'Google Drive: baixar o arquivo diretamente do Drive e comparar seu SHA-256.',steps:[
  'No Google Drive, abra a pasta de backups do HA e localize o arquivo pela data e pelo identificador do backup listado neste relatório. Baixe uma cópia para uma máquina de validação, preservando o original.',
  'Calcule o SHA-256 do arquivo baixado (PowerShell: Get-FileHash -Algorithm SHA256 "<arquivo-baixado>") e compare com o hash do mesmo backup já verificado no PBS, TrueNAS ou HA local. Datas parecidas ou nomes iguais não bastam: confira também identificador e tamanho.',
  'Para concluir a checagem no painel, o conector precisa fornecer leitura exclusiva do arquivo remoto. A ação de download atual do app pode escolher a cópia do HA; repetir essa ação não comprova a cópia no Drive.'
 ],confirmation:'Hashes e tamanhos do mesmo backup devem coincidir. A validação manual é externa: o conector atual não importa essa evidência, portanto o CP-Backup manterá a pendência remota até receber uma leitura direta comprovada.'};
 if(/priorizar o backup|gerenciador do HA|backup.*andamento|interrompida/i.test(reason))return {...common,category:'backup-priority',title:'Retomar a leitura após o backup do HA',summary:'PBS: aguardar o backup terminar e repetir a leitura desse destino.',steps:[
  'Em Home Assistant > Configurações > Sistema > Backups, confirme que a criação ou o envio do backup terminou. A verificação cede prioridade a essa rotina.',
  'No CP-Backup, abra Destinos, entre no destino afetado e clique em "Verificar cópias deste destino". A nova leitura será sequencial e pausará novamente se outro backup começar.',
  'Se a pendência se repetir mesmo com o gerenciador ocioso, confira a disponibilidade do armazenamento de rede no HA e o caminho informado em Destinos. Corrija acesso ou montagem e repita a verificação, mantendo agendas e retenções.'
 ]};
 if(/tamanho|maior que|diverge|hash.*difer|checksum|corromp/i.test(reason)||copy.integrity==='failed')return {...common,category:'copy-mismatch',title:'Investigar divergência sem apagar cópias',summary:'Divergência: conferir identificador, tamanho e hash antes de substituir qualquer arquivo.',steps:[
  'Preserve a cópia que apresentou divergência e o último backup validado. Confira se o arquivo terminou de ser transferido e se corresponde ao mesmo identificador e data.',
  'Atualize o catálogo e repita "Verificar cópias deste destino". Compare o tamanho e o SHA-256 com uma cópia validada do mesmo backup.',
  'Se a divergência persistir, investigue o armazenamento e refaça somente a transferência a partir da cópia válida por uma rotina já existente. Confirme o resultado antes de qualquer exclusão.'
 ]};
 return {...common,category:destination.unavailable?'destination-unavailable':'read-pending',title:destination.unavailable?'Restabelecer o acesso ao destino':'Concluir a leitura da cópia',summary:'Acesso/leitura: revisar o destino e repetir a verificação.',steps:[
  'No CP-Backup, abra Destinos e consulte servidor, caminho e mensagem de saúde. No HA, confirme que o armazenamento ou app está disponível; para NAS/PBS, confira montagem e permissão de leitura, e para nuvem, a autenticação no app.',
  'Corrija somente o acesso indicado, atualize o catálogo em Configurações > Encontrar backups deste HA e repita "Verificar cópias deste destino".',
  'Se este destino não será mais acompanhado, desmarque-o em Configurações e clique em "Salvar alterações". Isso retira apenas o vínculo do painel e preserva os arquivos, a agenda e a retenção do HA.'
 ]};
}
