# Cliente público do Backup

Este diretório contém apenas a interface, o consentimento OAuth, metadados e delegação para o pacote nativo assinado. Não inclui a implementação dos conectores, do catálogo, da verificação ou do restore.

## Instalação na plataforma

1. Atualize o Core CloudPelizzon para a revisão que disponibiliza o Backup.
2. Na Visão Geral, consulte o cartão Inteligência de Backups. O estado vem de uma resposta assinada vinculada à instalação.
3. Escolha **Iniciar teste de 7 dias**. Confirme somente quando quiser iniciar a avaliação. A preparação verifica Supervisor, amd64, Python 3.14 e a dependência de relatórios.
4. Se o HA precisar reiniciar para reconhecer a nova integração, a tela informa que o Trial não começou. Faça o reinício em uma janela segura e repita a ativação. Nenhum reinício automático é executado pelo instalador.
5. A autoridade inicia ou retoma o prazo original e entrega os binários assinados. Uma reinstalação não concede mais sete dias.
6. Abra o Backup e acesse Configurações. O catálogo nativo do HA usa a sessão existente. Conexões externas pedem as credenciais do próprio cliente e permitem testar e selecionar recursos antes de salvar.
7. Instale o aplicativo CP-Backup Recovery Engine pela loja de Apps do HA para habilitar o motor de restore. Consulte as instruções em `cp_backup_agent/README.md` neste repositório.

## Contratação

Ao encerrar o Trial, **Contratar módulo** abre o fluxo comercial já existente. O Backup não cria pedidos nem pagamentos automaticamente. Após a licença estar ativa e vinculada à instalação, **Instalar módulo** solicita o mesmo pacote privado na edição paga. A verificação nativa da licença continua sendo obrigatória.

## Preservação e limites

- Expirar o Trial não exclui backups nem muda suas agendas e retenções.
- O módulo não oferece uma API de prune ou exclusão de arquivos.
- A avaliação não restaura o HA automaticamente. **Verificar sem restaurar** confere o preparo; **Cancelar verificação** encerra a preparação antes do envio ao Supervisor.
- Um restore já aceito pelo Supervisor precisa ser acompanhado até o resultado e não é apresentado como cancelado.
- Os conectores PBS, TrueNAS, PVE, VirtualBox e Google Drive fornecem descoberta/inventário conforme a capacidade exposta. Conexão de inventário não equivale a permissão universal para restaurar máquinas.
- O pacote desta revisão suporta HA OS/Supervised amd64 com Python 3.14. Outras arquiteturas são recusadas antes da ativação do Trial.

Manual do cliente: https://documentacao.cloudpelizzon.com.br/backup

## Estado da publicação

O serviço privado de distribuição comercial está instalado. O cliente é distribuído na release 7.0.23 do Core, com Backup 0.14.7 e motor 0.2.0. Um restore completo não foi executado para publicar esta revisão; a leitura/hash e a verificação sem restaurar não comprovam uma restauração completa.

## Ativação vinculada produção e homologação

A licença inclui **um HA principal e um destino limitado à recuperação**, do mesmo cliente. A homologação fica ativada por essa autorização, sem um segundo Trial.

1. No cartão do Backup na plataforma da homologação, clique em **Gerar chave de ativação do destino** e copie a chave.
2. Na produção, clique em **Ativar homologação pela produção**, cole a chave e confirme. Mantenha a tela do destino aberta.
3. A homologação receberá o pacote restrito e mostrará **Destino ativado**. Se indicado, registre o menu com um reinício seguro do Core.
4. Instale/inicie o aplicativo de recuperação. O pareamento de transferência é separado da licença e pode ser concluído posteriormente no Restore; há botão **Copiar código** nessa tela.

A chave inicial expira em dez minutos. O vínculo autorizado permanece; a autorização local é renovada conforme o direito da produção. No Trial da origem, o destino não recebe prazo adicional. O destino tem somente recebimento, verificação, restauração, observação e cancelamento de preparos; não possui catálogo, integrações ou rotinas completas. Restaurar a identidade do principal em outro hardware não libera outro módulo completo. Trocar destino exige revogar o anterior. Promoção a principal não é automática.
