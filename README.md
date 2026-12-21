# CloudPelizzon para Home Assistant

![CloudPelizzon](custom_components/cloudpelizzon/ui/core/cloudpelizzon-logo.png)

**AUTOMAÇÃO PARA UM FUTURO MELHOR**

## Versão 9.0.10

Reúne os ajustes de comandos e volume da Alexa e os guias de instalação atualizados. Preserva a Iluminação Mobile final da 9.0.9: **Grafite, Flux e Neo Soft**, filtros por cômodo, rolagem, retorno das configurações e atualização somente da lâmpada acionada.

- [Instalação completa, com telas e setas](https://documentacao.cloudpelizzon.com.br/cliente/instalacao-cloudpelizzon)
- [Baixar pelo Marketplace: link do GitHub e cada clique](https://documentacao.cloudpelizzon.com.br/cliente/instalacao-cloudpelizzon/marketplace-hacs)
- [Documentação e manuais](https://documentacao.cloudpelizzon.com.br)
- [Notas desta versão](docs/release-9.0.10.md)

## Instalar pela primeira vez

1. No Home Assistant, abra **Configurações → Marketplace**. Em uma versão antiga que ainda usa HACS, atualize ou consulte o guia compatível com sua instalação.
2. Abra **Adicionar por link** e cole o endereço completo: `https://github.com/cloudpelizzon/homeassistant`.
3. Confira o nome CloudPelizzon e conclua **Adicionar**. Abra a integração no Marketplace e clique em **Instalar**. Use a versão estável disponível; não é necessário ativar pré-lançamentos.
4. Ao terminar o download, **reinicie o Home Assistant** pelo controle do próprio HA, em uma janela apropriada e sem tarefas de backup em andamento. Baixar os arquivos ainda não adiciona a integração.
5. Depois que o HA voltar, abra **Configurações → Dispositivos e serviços → Adicionar integração**.
6. Na busca, digite **CloudPelizzon** e selecione o resultado. Leia o cadastro e os consentimentos e conclua as etapas mostradas. O guia ilustrado explica cada campo.
7. Abra o painel **CloudPelizzon** na barra lateral. Escolha o módulo desejado e confira requisitos e permissões. Instalar não ativa Trial ou concede uma licença automaticamente.

Já tem a integração? Atualize pelo Marketplace; não remova a integração nem apague `.storage`. Preserve configurações, identidade, licenças e histórico. Na instalação manual, extraia `cloudpelizzon.zip` em `custom_components/cloudpelizzon/`; `manifest.json` deve ficar diretamente nessa pasta.

## Iluminação e Alexa

A Iluminação usa o mesmo cadastro nas três visões. Áreas e fotos do HA podem ser usadas sem substituir personalizações existentes. Uma entidade é um item individual do HA: por exemplo, `light.luz_da_sala` é a luz da sala; um cômodo agrupa esses itens.

Na Alexa, aceitar um comando e confirmar som no aparelho são resultados diferentes. A interface aguarda evidência de reprodução. Volume, pausa e demais controles usam o destino escolhido; limites da Amazon são informados e respeitados. A correção reduz pedidos duplicados e retentativas ocultas, mas não garante uma latência fixa em serviços externos.

## Acesso e distribuição

O Inventário Free mantém seus limites próprios de 10 equipamentos e 2 cômodos completos; recursos comerciais dependem da autorização correspondente. Quando oferecido, o Trial é explícito, de sete dias por módulo segundo o servidor. Reinstalar não reinicia o prazo.

Este repositório distribui interfaces e adaptadores públicos. Motores comerciais são entregues pelos canais privados autorizados em pacotes assinados. O CP-ALEXA usa x86_64 / Python 3.14 / Linux musl; confira a compatibilidade no guia. Manuais técnicos exigem acesso próprio no site. O NOC pessoal não integra o produto.

O ZIP não inclui credenciais, bancos, automações pessoais, backups, fontes comerciais ou dados de clientes. A atualização não autoriza ações em aparelhos nem muda políticas de backup. [Abrir um chamado, com passo a passo](https://documentacao.cloudpelizzon.com.br/cliente/chamados).
