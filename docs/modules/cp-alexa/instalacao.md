# Instalar ou atualizar o CP-ALEXA 0.5.4

## Entenda as duas versões
**CloudPelizzon 9.0.10** é a versão da integração instalada no Home Assistant. **CP-ALEXA 0.5.4** é a versão do módulo Alexa. O Marketplace atualiza a integração; o botão de instalação do módulo baixa o pacote privado autorizado.

## Compatibilidade desta distribuição
O pacote nativo publicado é para **x86_64, Python 3.14, Linux musl**, usado pelo contêiner compatível do Home Assistant. Outras arquiteturas, como ARM/Raspberry Pi, não estão incluídas neste pacote. A verificação de compatibilidade ocorre antes da solicitação de início do Trial. Não inicie um Trial por uma interface antiga para contornar essa verificação.

## Atualizar a integração
1. Faça um backup do Home Assistant pelo procedimento habitual da sua instalação.
2. Abra Configurações → Marketplace e localize **CloudPelizzon**. Se ainda não estiver cadastrado, adicione `https://github.com/cloudpelizzon/homeassistant` como repositório de integração.
3. Selecione **9.0.10** e baixe a atualização. A atualização não inicia nem renova um Trial.
4. Reinicie o Home Assistant pelo menu do próprio HA. Durante esse reinício, as automações ficam temporariamente indisponíveis; seus arquivos não são alterados por este módulo.
5. Abra CloudPelizzon e atualize a página do navegador. Localize **CP-ALEXA**.

## Instalar durante o Trial
1. Confira os requisitos de conexão e compatibilidade.
2. Clique em **Iniciar teste de 7 dias** e confirme quando estiver pronto. O prazo começa nessa confirmação aceita pelo servidor.
3. No cartão de teste em andamento, clique em **Instalar CP-ALEXA**. Nos detalhes, clique no botão para baixar e instalar o módulo.
4. Aguarde a confirmação do download e da instalação. O HA verifica a assinatura, a integridade e a compatibilidade antes de carregar a biblioteca.
5. Atualize o painel e clique em **Abrir módulo**. Configure seus serviços de música e selecione as Alexas.

## Instalar com licença comercial
Com a licença comercial confirmada, o cartão oferece a instalação do módulo. Use o mesmo botão de baixar e instalar. Não é necessário iniciar um Trial quando já existe licença válida.

## Atualizar uma instalação existente
Atualize o cliente pelo Marketplace e reinicie o HA. A versão do pacote esperado acompanha o cliente. Se o cartão apresentar instalação pendente, conclua a instalação do CP-ALEXA pelos detalhes do módulo. A identidade, os vínculos e os dados existentes são mantidos; não exclua a integração nem apague a pasta `.storage`.

## Instalações com correção temporária
Se o suporte instalou um helper temporário para comandos da Alexa, solicite a substituição controlada antes de ativar o pacote oficial. Não deixe duas camadas simultâneas e não apague arquivos por tentativa. O instalador recusa essa coexistência.

## Se não funcionar
- **Plataforma incompatível:** este pacote não atende a arquitetura/ABI do seu HA. Não force a instalação nem use binários de outra plataforma.
- **Acesso não confirmado:** confira internet, instalação vinculada e estado do Trial ou licença no Portal.
- **Download indisponível:** mantenha a configuração atual e tente novamente quando o serviço estiver acessível. Não substitua o arquivo manualmente.
- **Teste encerrado:** use **Contratar módulo** e conclua o fluxo comercial no Portal. O acesso depende da confirmação da licença; não há compra automática.
- **Versão antiga na tela:** confirme a versão da integração no HA e atualize a página do navegador após o reinício.

As automações e scripts da residência não são distribuídos, apagados ou reescritos pelo instalador. A biblioteca Amazon Music permanece pendente de aprovação. Assinaturas dos serviços musicais são independentes do Trial do CP-ALEXA.


[Conheca as 11 telas e seus exemplos de uso](telas.md).

[Guia completo de instalação da integração, com telas e setas](https://documentacao.cloudpelizzon.com.br/cliente/instalacao-cloudpelizzon).
[Como abrir e acompanhar um chamado](https://documentacao.cloudpelizzon.com.br/cliente/chamados).
