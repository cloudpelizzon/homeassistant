# CP-ALEXA — Trial de 7 dias e contratação

Antes de começar, atualize para CloudPelizzon **8.0.6** e confira a [compatibilidade e instalação](instalacao.md).

## Antes de começar
O Trial libera o módulo CP-ALEXA por 7 dias corridos. Ele começa somente quando você confirma **Iniciar teste de 7 dias**. Abrir o painel, atualizar a página ou reiniciar o Home Assistant não inicia nem renova o prazo. Cada cliente pode usar o Trial deste módulo uma única vez; trocar a instalação não cria um novo período.

O Trial do módulo não inclui assinaturas de Deezer, Spotify ou YouTube Music. Esses serviços mantêm seus próprios requisitos. A biblioteca do Amazon Music continua aguardando aprovação e não é liberada pelo Trial.

## 1. Iniciar o teste
1. Entre no Home Assistant com uma conta administradora.
2. Abra **CloudPelizzon** e localize **CP-ALEXA** entre os módulos disponíveis.
3. Confira que aparece **Teste disponível**.
4. Clique em **Iniciar teste de 7 dias**. Leia a confirmação e confirme somente quando estiver pronto para configurar e usar o módulo.
5. Aguarde a atualização. O cartão deve indicar **Teste em andamento** e o tempo restante.
6. Abra o módulo. Se a instalação local ainda estiver pendente, use a opção de instalar apresentada pelo painel e aguarde sua conclusão.

Se a conexão cair durante a ativação, atualize o status antes de tentar de novo. O servidor pode já ter registrado o início; uma nova tentativa não deve reiniciar o prazo. Se houver “Verificação pendente”, restabeleça a conexão e atualize o painel.

## 2. Configurar e usar
Abra **Music → Conectar conta**, escolha o serviço e siga o guia do Music Assistant. Depois escolha a Alexa de destino. Para alertas de aparelhos offline, abra **Configuração** e escolha principal, secundária e o script de notificações da instalação. Habilite esse recurso apenas se desejar. O script continua responsável por suas regras de silêncio e demais condições.

## 3. Entender o vencimento
Ao completar 7 dias, o servidor encerra o Trial e bloqueia novas operações autorizadas pelo módulo. Alterar o relógio do computador, atualizar a página ou reiniciar o HA não concede mais tempo. O período técnico de retenção posterior não é uma extensão do uso gratuito.

As automações e scripts já existentes na casa não são apagados, desabilitados ou reescritos para cobrar a contratação. Uma ação já encaminhada à Alexa ou ao script central pode terminar normalmente.

## 4. Contratar
1. No cartão do CP-ALEXA, abra a opção de contratação ou acesse o Portal do Cliente.
2. Entre com a conta vinculada à instalação correta.
3. Escolha CP-ALEXA e siga o fluxo comercial apresentado no Portal.
4. Aguarde a confirmação comercial e a emissão da licença. Abrir a página de contratação ou iniciar um pedido não libera o módulo.
5. Volte ao CloudPelizzon e atualize o status. Com a licença válida, o cartão passa para **Contratado**; use **Instalar** caso ainda falte a instalação local ou **Abrir módulo** quando ela estiver pronta.

É possível contratar durante o Trial. Não é necessário esperar os 7 dias terminarem. A licença comercial confirmada passa a governar o acesso. O vencimento do Trial não realiza compra nem cobrança automática.

## Ajuda
Se o pagamento já estiver confirmado e o acesso não tiver atualizado, confira a instalação selecionada no Portal e solicite suporte pelo canal oficial. Não envie senhas, cookies, ARL ou códigos de sessão.

Manual completo: https://documentacao.cloudpelizzon.com.br/modulos/alexa
Alertas offline: https://documentacao.cloudpelizzon.com.br/modulos/alexa/notificacoes
