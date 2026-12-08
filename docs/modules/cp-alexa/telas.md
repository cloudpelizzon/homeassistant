# CP-ALEXA: telas e funcionalidades

Atualizado em 08/12/2026. Disponível no pacote CloudPelizzon 9.0.8; motor CP-ALEXA 0.5.3. Capturas reais de referência da versão 0.5.0.

## Visão geral — sua casa conectada

Acompanhe quantas Alexas estão disponíveis, quais filas estão em reprodução, os aparelhos preparados para Music e os pontos que precisam de atenção. Os cards por ambiente mostram o aparelho e seu estado, com atalhos para música, mensagens e ajuste de volume.

**Na prática:** Comece por esta tela para escolher um ambiente e abrir seus controles. Os números da captura representam esta instalação e variam conforme os aparelhos e as integrações da sua casa.

![Visão geral — sua casa conectada](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/01-visao-geral.webp)

## Dispositivos — cada Alexa em seu ambiente

Veja os aparelhos identificados pela integração, com nome, modelo, ambiente e disponibilidade. Cada card reúne o volume, os controles de reprodução disponíveis e os atalhos Ouvir aqui, Mensagem e Detalhes.

**Na prática:** Selecione Ouvir aqui para escolher o destino da música ou Mensagem para preparar uma comunicação. Controles indisponíveis dependem do estado e do modo de reprodução informado pelo aparelho.

![Dispositivos — cada Alexa em seu ambiente](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/02-dispositivos.webp)

## Music — músicas e playlists em um só lugar

Escolha o serviço nos botões superiores e veja se a conta está conectada ou precisa de autorização. Navegue por favoritas, playlists, álbuns, artistas e gêneros, pesquise no catálogo e selecione a Alexa de destino. O player inferior informa a faixa, sua origem e os controles disponíveis.

**Na prática:** Deezer e YouTube Music estão conectados na instalação mostrada. Spotify exige conexão e assinatura compatível. As bibliotecas são reunidas pelo Music Assistant. A biblioteca do Amazon Music aguarda aprovação da Amazon e ainda não oferece importação de músicas ou playlists no módulo. Todas as Alexas disponíveis não equivale a um grupo sincronizado; Multi-Room usa grupos existentes no app Alexa.

![Music — músicas e playlists em um só lugar](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/03-music.webp)

## Comunicação — sua mensagem no ambiente certo

Selecione explicitamente quem deve ouvir, escreva a mensagem ou use uma sugestão e escolha entre fala e anúncio com aviso. A tela mostra o destino antes do envio e permite usar os aparelhos incluídos nas preferências ou o destino atual de Music.

**Na prática:** Envie O jantar está pronto para os ambientes selecionados. A mensagem pode interromper o áudio e não há promessa de retomada automática. O texto da mensagem não é guardado no histórico do módulo.

![Comunicação — sua mensagem no ambiente certo](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/04-comunicacao.webp)

## Mesa de controle — volumes e reprodução

Compare os aparelhos lado a lado, procure por nome, modelo ou ambiente e filtre por disponibilidade, reprodução ou vínculo. Ajuste o volume individualmente e acesse a biblioteca, a comunicação e os detalhes do aparelho.

**Na prática:** Reduza o volume do escritório e confira o da sala na mesma tela. Os controles apresentados respeitam o modo de reprodução; quando indicado, use Controlar no modo Amazon. A reprodução sincronizada depende de um grupo Multi-Room configurado no app Alexa.

![Mesa de controle — volumes e reprodução](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/05-mesa-controle.webp)

## Ações e rotinas — atalhos para o dia a dia

Escolha uma Alexa e envie pedidos como previsão do tempo, resumo de notícias, timer, lembretes, lista de compras, agenda e alarmes. Os cards mostram o pedido correspondente e o botão Executar agora.

**Na prática:** Selecione o aparelho antes de iniciar um timer de 10 minutos. As respostas e os dados disponíveis dependem da conta Amazon, das configurações e dos serviços habilitados; o atalho não cria automaticamente uma automação no Home Assistant.

![Ações e rotinas — atalhos para o dia a dia](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/06-acoes-rotinas.webp)

## Jogos e skills — diversão na tela e por voz

Os jogos locais incluem Palavra secreta, Desafio de cálculo, Repita a sequência e Quebre a senha. Em Skills na Alexa, use atalhos de voz no aparelho escolhido e cadastre ou edite seus comandos favoritos.

**Na prática:** Use Jogar na tela para um jogo local. Para uma skill como Show do Milhão, escolha Abrir na Alexa e continue por voz. A skill pode exigir ativação na conta Amazon e sua disponibilidade depende do serviço.

![Jogos e skills — diversão na tela e por voz](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/07-jogos-skills.webp)

## Entretenimento — experiências para a família

Explore atalhos para piadas, histórias, imitações, curiosidades, sons para relaxar e rádio ao vivo. Os cards organizam as opções por momento e permitem solicitar a experiência ao aparelho selecionado.

**Na prática:** Experimente uma história ou informe o nome da estação para pedir uma rádio. O conteúdo reproduzido e eventuais requisitos de assinatura dependem do que está disponível na sua conta e nos serviços da Alexa.

![Entretenimento — experiências para a família](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/08-entretenimento.webp)

## Notícias — ler na fonte ou ouvir a manchete

Consulte cards com imagem, título, fonte e data de publicação. Abra a notícia na fonte original ou envie a manchete para a Alexa pelo botão Ouvir manchete.

**Na prática:** Escolha o aparelho antes de ouvir uma manchete e use Ler na fonte para acessar a reportagem. As notícias são conteúdo externo e mudam com o tempo; a captura mostra apenas um exemplo da tela, sem validar as afirmações publicadas.

![Notícias — ler na fonte ou ouvir a manchete](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/09-noticias.webp)

## Histórico — entenda o resultado dos pedidos

Consulte solicitações com ação, aparelho, data e estado. Os filtros separam todos os registros, pedidos aceitos, inícios confirmados e falhas, ajudando a entender o que o módulo enviou e o que foi confirmado.

**Na prática:** Pedido aceito significa que a solicitação foi recebida, não que houve som. Eventos de início dependem do retorno da Alexa. Os comandos locais pertencem ao usuário neste navegador; este histórico não é o histórico completo da conta Amazon.

![Histórico — entenda o resultado dos pedidos](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/10-historico.webp)

## Configuração — conexões e preferências

Confira a identificação dos aparelhos, a biblioteca musical apresentada e a preparação do áudio nas Alexas. Use os atalhos para gerenciar a conexão ou preparar os aparelhos. À direita, escolha quais Alexas recebem mensagens gerais.

**Na prática:** A preferência Receber mensagens gerais altera a seleção Todas incluídas da comunicação. Para conectar Deezer, Spotify ou YouTube Music, abra Music e Conectar conta: os guias explicam a autorização no Music Assistant e a preparação da Alexa. Amazon Music continua com a biblioteca aguardando aprovação.

![Configuração — conexões e preferências](../../../custom_components/cloudpelizzon/ui/core/showcase/alexa50/11-configuracao.webp)

## Instalar e atualizar

Consulte o [manual de instalação](instalacao.md). A galeria funciona antes de instalar o motor, sem ativar Trial ou conceder licença. Amazon Music aguarda aprovação.
