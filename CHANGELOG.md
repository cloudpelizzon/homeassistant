# CloudPelizzon 9.0.10

- **Alexa:** ponte autenticada para os Echos físicos, confirmação de reprodução por evidências, volume no rodapé e na tela de controle, prevenção de eventos de toque duplicados, consolidação do último volume e tratamento explícito de HTTP 429/Retry-After. O motor privado passa à 0.5.4; não há garantia de tempo fixo para chamadas da Amazon.
- **Iluminação Mobile:** preserva a composição final 340/343/344 da 9.0.9: Grafite, Flux e Neo Soft, filtros, rolagem, DOM estável, indicação por lâmpada e botão Voltar. Não reintroduz os layouts intermediários rejeitados.
- **Documentação:** guia Marketplace, GitHub, reinício e Adicionar integração; manuais com passos próprios, telas reais com dados demonstrativos, setas no campo/texto e termos explicados. A entrega completa do site permanece separada do ZIP, com manuais técnicos restritos.

A versão não altera arquivos, agendamentos ou retenção de backups. Não modifica automações ou pareamentos pessoais. O NOC pessoal continua separado.

Para ambientes com o helper temporário de Alexa, a futura ativação exige substituição controlada pelo pacote oficial antes de recriar o runtime; o pacote recusa duas camadas ativas simultaneamente. Essa preparação não executa a substituição, instalação ou reinício.

Capturas e testes isolados não comprovam áudio físico, latência de todas as lâmpadas nem restauração de backups em produção. Consulte o relatório do candidato antes de aprovar a publicação.


# CloudPelizzon 9.0.9 - 17/12/2026

- Iluminacao Mobile: tres visoes Grafite/Flux/Neo Soft, rolagem continua e filtros por comodo; DOM estavel e feedback somente na lampada acionada, com retorno das configuracoes. Areas e fotos existentes do HA na instalacao nova, sem substituir configuracao personalizada.
- Manutencao: Economizado em centavos, selecao de multiplos destinos Alexa/iPhone autorizados, confirmacao local licenciada e preservacao de silencio/volume; grade por categoria e navegacao sem perda de formulario.
- Backup: nomes de exibicao TrueNAS/Proxmox preservando IDs; OAuth Google somente leitura com entrada migrada; retomada limitada de quota e validacao por hashes reais contra leitura independente, com cancelamento dos hooks no unload.
- Interface: confirmacao de carregamento pelo runtime ativo, cache limitado e navegacao estavel entre os modulos.

Sem mudanca de retencao, automacoes, identidade ou licenca. NOC pessoal e documentacao sao entregas separadas e nao entram no ZIP da integracao.

# CloudPelizzon 9.0.8 — 08/12/2026

Corrige a atualização pelo Marketplace: a 9.0.7 tinha 106.035.418 bytes descompactados, acima do limite de 104.857.600 bytes (100 MiB). O Marketplace rejeitava a extração com a mensagem genérica cloudpelizzon.zip was not downloaded, mesmo com o download concluído.

As 11 capturas reais do CP-ALEXA foram convertidas para WebP sem perda de pixels. Todas as telas e explicações permanecem disponíveis; motor 0.5.3, automações, scripts, Trial e licenças não foram modificados. O pacote passa a respeitar o limite do Marketplace sem alterar ou desativar suas proteções.

Atualize diretamente da 9.0.6 ou 9.0.7 para 9.0.8 pelo Marketplace. Não é necessário instalar a 9.0.7 primeiro, remover a integração ou apagar dados. Siga o pedido de reinício do próprio Home Assistant em uma janela adequada.

# CloudPelizzon 9.0.7 — 08/12/2026

Corrige a apresentação do CP-ALEXA em instalações limpas: o pacote público passa a incluir as 11 capturas reais usadas no carrossel e nos detalhes, com descrição e exemplo de uso de cada tela.

- Inclui Visão geral, Dispositivos, Music, Comunicação, Mesa de controle, Ações e rotinas, Jogos e skills, Entretenimento, Notícias, Histórico e Configuração.
- Explica Music Assistant, seleção de destino, notificações configuráveis e o estado de aprovação da biblioteca Amazon Music.
- Substitui descrições conceituais antigas por recursos da apresentação atual.
- Atualiza manuais de cliente e técnico e o identificador de cache da interface.

A versão da plataforma é 9.0.7; o motor CP-ALEXA permanece 0.5.3. Esta alteração não modifica automações, scripts, licenças, Trial ou os motores privados. As capturas são referências da versão 0.5.0; aparelhos e dados variam por instalação.

Atualize CloudPelizzon pelo Marketplace do Home Assistant. Confira o backup habitual e siga as instruções de reinício do próprio HA em uma janela adequada. Não remova a integração nem restaure a instalação para atualizar a galeria.

## CloudPelizzon 9.0.6 - CP-ALEXA 0.5.3 (08/12/2026)

Instalacao oficial com pacote compilado e assinado, Trial explicito de 7 dias e posterior contratacao. Fontes do motor permanecem privados. Pacote Alexa: x86_64 / Python 3.14 / Linux musl. Consulte o [guia de instalacao](docs/modules/cp-alexa/instalacao.md) e as [notas do modulo](docs/modules/cp-alexa/0.5.3.md).

## 8.0.3 - Manutenção local e Backup na plataforma

- Liga o motor assinado da Manutenção ao banco original após provisionamento explícito. A autorização continua sendo conferida em cada operação.
- Integra o Backup ao menu da plataforma, incluindo sua abertura pela barra lateral do Home Assistant.
- Carrega o Backup somente quando aberto e mantém a navegação dos demais módulos.
- Mostra Finanças na barra somente com instalação local confirmada e mantém Licença/Atualizações no final.
- Preserva snapshots completos de Manutenção com limite de 2 MiB; demais requisições mantêm o limite anterior.

## 8.0.2 - Abertura do Backup e validação do Trial

- Corrige Abrir módulo para acessar o painel nativo do Backup.
- Confere consentimento explícito, retomada do Trial e bloqueio no vencimento pela interface. O prazo permanece sob controle da autoridade privada.
- Preserva dados, agendas, retenções e arquivos de backup.

## 8.0.1 - Apresentação e instalação do Backup

- Mantém o carrossel automático com capa e dez telas, retirando a captura anotada da plataforma. Detalhes mostram apenas dez telas.
- Corrige o selo de licença e os botões do instalador assinado nos detalhes e nas Atualizações.
- Inclui manual e notas do Backup no card e na seção de documentação.

## 8.0.0 - Oitavo módulo: Inteligência de Backups

- Adota a versão principal 8 para a chegada do oitavo módulo. O componente Backup permanece 0.14.7 e o aplicativo de recuperação 0.2.0.
- Inclui ativação da homologação vinculada à produção sem segundo Trial e botão para copiar o código de pareamento.
- Substitui 7.0.23 como release recomendada; atualizar a plataforma é necessário para disponibilizar os novos controles.

## 7.0.23 - Backup com Trial de 7 dias e distribuição privada

- Inclui o cliente de instalação do Backup 0.14.7 e a consulta assinada de Trial/licença.
- Preserva o prazo original do Trial em reinstalações e não o inicia enquanto faltar reinício para registrar a integração.
- Acrescenta o aplicativo público de recuperação 0.2.0, que carrega motores compilados e assinados distribuídos privadamente.
- Inclui 11 capturas reais com explicações, manual de instalação e links das notas do Backup.
- Mantém Verificar sem restaurar e cancelamento antes do envio nativo, sem alterar agendas, retenções ou excluir backups.
- Mantém motores e fontes proprietários fora da distribuição pública. Nenhum restore completo foi executado para publicar esta versão.

## 7.0.22 — Manutenção, Inventário e documentação da instalação

- Corrige imagens, prévias, escala e altura dos cadastros e editores de Manutenção.
- Melhora os cadastros do Inventário, a tela cheia da rede e as plantas 2D/3D, preservando os equipamentos posicionados.
- Padroniza relatórios PDF/Excel, cabeçalhos institucionais, indicadores exclusivos e histórico legível.
- Permite ajustar zoom e recorte da rede antes da impressão; melhora carregamento dos modelos e captura 3D com fundo branco.
- Inclui adaptadores de replicação consentida e atualização segura de abas por hashes portáveis.
- Reduz o pacote com imagens oficiais em WebP sem perda, preservando o logo original.
- Mantém motores comerciais, fontes proprietários, dados e configurações pessoais fora da distribuição pública.

## 7.0.21

- Move integration file reads and timezone loading off the Home Assistant event loop.

## 7.0.6 — localização e tela cheia do Inventário, formulário de Manutenção

## 7.0.16

- Padroniza as versões exibidas em Atualizações e identifica revisões legadas.
- Valida SemVer ao gerar o pacote da integração.

## 7.0.15

- Keep the Finance gallery at its original resolution with smaller WebP files.
- Check both compressed and extracted sizes against the Marketplace limits.

## 7.0.14

- Give the installed Core version its own card in Updates.
- Show the Finance trial offer for unlicensed installations and improve Finance showcase image quality.
- Improve Control Center navigation and the readability of module status badges.

## 7.0.13

- Show the installed Core version and report the active Inventory and Maintenance packages in the Updates tab.
- Keep local information available during Release Center outages and list stable publications separately from installed versions.

## 7.0.12

- Open showcase images in native fullscreen and fill the viewport when fullscreen is unavailable, including in scaled Home Assistant panels.

## 7.0.11

- Open showcase and detail images in a viewport-sized modal.
- Explain each screen with examples and add Security screenshots using synthetic data.

## 7.0.10

- Corrige a abertura do Inventário com motores licenciados que usam a paginação anterior.
- Associa cada imagem do carrossel à sua descrição na página de detalhes dos módulos.

- Inventário: ao digitar um local no cadastro do equipamento, o formulário seleciona o modo manual e salva o local informado.
- Inventário: o mapa ocupa toda a janela mesmo quando o navegador impede a tela cheia nativa.
- Manutenção: as telas de seleção do serviço e registro da execução ganharam mais espaço e se ajustam a telas menores.

## 7.0.5 — navegação e edição do Inventário

- Tela cheia do mapa usa o viewport real e sai com Escape.
- Descobertas Free com busca, páginas de 50/100 itens e opção Mostrar todos.
- Cadastro com escala compacta, rolagem contínua por seção e sem Anterior/Próxima para campos.
- Abertura e navegação do módulo começam no topo; atualizações periódicas preservam a posição.

## 7.0.4 — leitura e contraste dos detalhes dos módulos

- Descrições ampliadas, texto claro e espaçamento confortável nos detalhes dos módulos.
- Cards com até três colunas, adaptação para celular e legendas legíveis na galeria.
- Preserva a densidade compacta das demais telas e o limite de download do Marketplace.

## 7.0.3 — correção do limite de download do Marketplace

- Pacote abaixo de 90 MiB, com margem para o limite de 100 MiB do Marketplace.
- Banners convertidos para WebP sem perdas: mesmos pixels, dimensões e conteúdo; todas as imagens e funcionalidades preservadas.
- Verificação automática do ZIP final e de seu tamanho em cada validação.

# Notas de versão

## 7.0.2 — experiência compartilhada do Inventário Free e Full

- O Free usa os mesmos editores de cadastro, diagrama e cômodos 2D/3D da versão completa. A tela simplificada da 7.0.1 foi substituída.
- Limites permanentes: dez equipamentos e dois cômodos completos, conferidos no servidor. O Inventário não tem Trial.
- Cadastro com seis abas: identificação, rede, localização, compra/garantia, ciclo de vida e foto/observações. Inclui ícones, foto do equipamento, patrimônio e cálculo da depreciação anual; somente os anexos de NF e garantia permanecem pagos dentro do cadastro.
- As descobertas aproveitam o tipo e as classes das entidades do HA para inserir os ícones correspondentes. Identificações sem evidência permanecem genéricas e editáveis.
- Mesmos controles de móveis, materiais, paredes, portas, cobertura, altura dos dispositivos e cenas 3D nos dois cômodos. Posições, ligações e alterações ficam no HA, com desfazer e proteção contra gravação de uma versão antiga.
- Conversão da planta básica anterior sem apagar cadastros. Um eventual terceiro cômodo anterior fica preservado no armazenamento, fora dos dois ambientes ativos da versão Free.
- Impressão/exportação, descoberta ativa/agendada, conectores e integrações comerciais continuam licenciados. Os motores proprietários não integram o pacote público.
- Modelos 3D públicos de veículos CC BY incluídos com atribuição, sem componentes executáveis privados.
- Galeria com as seis imagens autorizadas da homologação, capa preservada e 12 funcionalidades da versão Full detalhadas para conhecer e contratar.

## 7.0.1 — mapas básicos no Inventário Free

- O Free abre um diagrama real de até dez equipamentos, com posições e ligações manuais salvas localmente. Clique no equipamento para editar seu cadastro.
- Planta 2D de um andar com até três cômodos editáveis: nome, medidas, alocação e movimentação dos equipamentos.
- Cadastro básico simplificado, incluindo tipo, IP, fabricante, modelo, série e observações. Seleção dos dispositivos já registrados no HA preservada.
- Organização automática, plantas avançadas/3D, impressão, descoberta ativa e demais integrações continuam exclusivos da versão completa. O Free não tem Trial e não inclui motores comerciais.
- Validação no servidor dos limites, vínculos e coordenadas; gravação atômica com revisão para impedir sobrescrita silenciosa entre sessões.

## 7.0.0 — distribuição estável do cliente público

- Publicação como release estável, disponível sem habilitar versões alpha no Marketplace / HACS.
- Manual de instalação revisado para Marketplace no HA 2026.11 e HACS nas versões anteriores, com link oficial para cadastro do repositório.
- Mantém cadastro ampliado, etapas sem rolagem interna e visualização de anexos na versão completa.
- Inventário Free permanente até dez equipamentos, sem Trial. As licenças e os prazos dos demais módulos são preservados.
- Mantém a distribuição separada dos motores comerciais e a verificação de integridade dos pacotes privados.
- Verificação adicional do cliente e do Inventário Free no runtime oficial HA 2026.11.0, além do HA 2026.10.1.

Publicar a release estável não inclui automaticamente o repositório no catálogo global do Marketplace. Até a aprovação desse catálogo, use o link oficial de repositório personalizado descrito no README.

## 7.0.0-alpha.62 — cadastro ampliado e documentos do Inventário

- Cadastro ocupa quase toda a tela, independentemente da escala compacta do módulo.
- Etapas Anterior/Próxima distribuem os campos sem rolagem interna, preservando o preenchimento.
- Anexos separados de nota fiscal e garantia na versão completa, com upload privado de até 10 MB por arquivo.
- Visualização interna de PDF, JPG, PNG e XML da NF-e, mantendo as opções Baixar, Substituir e Remover.
- Conferência SHA-256 dos arquivos e descarte das URLs temporárias ao fechar a visualização.
- Referência pública atualizada para o motor comercial compatível; o motor compilado e os fontes privados não integram o GitHub.
- Inventário Free continua permanente, limitado a dez equipamentos, sem Trial nem acesso aos anexos comerciais.

## 7.0.0-alpha.61 — Inventário gratuito, sem Trial

- Cadastro básico local de até dez equipamentos, com seleção no registro do HA e limite aplicado no backend.
- Menus comerciais visíveis e bloqueados; motores privados e autorizações individuais ficam fora do pacote público.
- Catálogo, detalhes, Atualizações e links do Inventário integrados à interface.
- Escala compacta de desktop e formulários consistentes com navegador em 100%.
- Compatibilidade de leitura dos pacotes comerciais compilados já instalados, sem transformar licença exibida em confirmação de instalação.
- Interface compatível com depreciação anual no motor completo; cálculo comercial não é disponibilizado pelo conector gratuito.
- Mantém os fluxos de Trial dos cinco módulos anteriores e não cria um Trial de Inventário.


## 7.0.0-alpha.60 — acompanhamento de trials por módulo

- Envia observações por módulo no cadastro Fleet consentido, com consulta de status somente leitura.
- Abrange o catálogo completo e distingue presença instalada, prazo registrado e status não confirmado.
- Preserva identidades e datas dos testes existentes. A associação administrativa usa o vínculo oficial Core/trial.
- Mantém o envio básico quando a consulta de módulos falha, sem ativar ou renovar testes.
- Documenta atualização, consentimento e separação entre o cliente público e os serviços privados.

## 7.0.0-alpha.59 — estabilidade da telemetria

- Corrige bloqueios prolongados da interface do HA durante a coleta periódica de telemetria. A coleta passa a iterar o cadastro de dispositivos uma única vez e usa uma tabela local para os cruzamentos por entidade.
- Mantém compatibilidade com as versões que expõem o cadastro como mapeamento e com as que iteram os dispositivos diretamente. Não altera a seleção ou as contagens do diagnóstico.
- Filtra os manuais e notas de módulos na aba Atualizações pelas licenças confirmadas pelo servidor. Core e documentação geral permanecem disponíveis.
- Inclui regressões com 12.000 entidades e 1.000 dispositivos, preservando as contagens e rejeitando o uso das consultas obsoletas. Não inicia Trials nem modifica licenças ou cadastros.
- Amplia as regressões da oferta de Iluminação para cadastro novo: estado assinado disponível, consulta não verificada, teste expirado e distinção entre contratado e instalado. A ativação explícita exige preparação nativa e sessão autorizada; falhas não disparam ativação nem repetição automática.
- Documenta a separação entre esta atualização do cliente HA e as correções operacionais dos serviços privados em [Guia desta atualização](docs/atualizacao-alpha59.md).

## 7.0.0-alpha.58 — inicialização da Iluminação

- Remove o registro duplicado dos controles de Iluminação durante a inicialização do cliente público.
- Mantém um único responsável pelo registro e pela liberação dos comandos. Falhas de registro não deixam perfil ou comandos parciais pendurados.
- Inclui testes de inicialização conjunta do transporte e perfil, conflito com comando preexistente e a cadeia de registro do Runtime. Nenhum Trial ou dispositivo é acionado nos testes.

## 7.0.0-alpha.57 — atualização de instalações legadas

- Mantém a entrada existente, opções e arquivos locais; não exige excluir a integração para atualizar o cadastro técnico.
- Instalações antigas sem identidade SDK apresentam a confirmação nativa no Home Assistant. Sem consentimento não há provisionamento nem envio ao Fleet.
- A atualização exige uma identidade Core existente válida e não inicia ou renova Trials. Cadastros legados ficam preservados; conversão de dados entre motores precisa de validação própria.

## 7.0.0-alpha.56 — TRIAL — 26/10/2026

### Cliente e navegação

- Reúne as cinco interfaces desenvolvidas com seus adaptadores públicos, incluindo Iluminação.
- Reduz a renderização de módulos ocultos, agrega atualizações de estado e preserva a navegação mais recente.
- Mantém aberta a apresentação de um módulo durante atualizações em segundo plano, com navegação entre as apresentações e descrições correspondentes.
- Usa as imagens oficiais do catálogo e distingue Segurança Pro desenvolvida de Segurança base em desenvolvimento.
- Oferece controle de animações no cabeçalho, com preferência do navegador, e atualiza o diálogo de licenças e os links de documentação.
- Preserva os relatórios financeiros, exportações, topologia Solar e controles explícitos de Segurança e Automações.

### Iluminação

- Inclui GRAFITE, FLUX e NEO SOFT sobre uma configuração compartilhada.
- Conecta inventário, ambientes, cadastro e controles nativos do HA por adaptadores públicos que exigem autorização remota assinada.
- Verifica a integridade da interface pelo mesmo inventário fechado utilizado pelos demais módulos.
- Exclui o bootstrap privado exclusivo de homologação e a migração específica de relés de uma residência. Nenhuma configuração de cliente é usada como padrão.

### Distribuição e autorização

- Publica somente o cliente TRIAL; motores comerciais, dados e segredos permanecem privados.
- Mantém a ativação explícita, a autoridade remota, os prazos do teste, as permissões nativas e a separação entre Trial e licença paga.
- Inclui pacote de instalação HACS/manual, verificações SHA-256 e inventário de origem revisado.

### Serviços externos

O registro de interesses, os e-mails, o Portal e a documentação são serviços independentes. Suas correções não são cópias de código de servidor dentro do pacote HA. Esta distribuição utiliza esses serviços pelos canais já autorizados.

### Validação

Os resultados da validação desta versão constam nos checks do commit da release. Os testes não ativam Trials reais, não enviam e-mails nem comandam dispositivos. A versão permanece em pré-lançamento; não equivale a aceite físico de todos os equipamentos ou de todas as instalações de clientes.
