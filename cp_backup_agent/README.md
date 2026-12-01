# CP-Backup Recovery Engine

O código público contém apenas o carregador de assinaturas e a interface. Os motores são distribuídos como binários assinados pelo serviço privado CloudPelizzon.

1. Instale o Backup pela plataforma CloudPelizzon com Trial ou licença.
2. Adicione este repositório à loja de Apps do HA: `https://github.com/cloudpelizzon/homeassistant`.
3. Instale e inicie **CP-Backup Recovery Engine**. O aplicativo requer Supervisor em amd64, HA 2026.11 e Python 3.14.
4. No módulo, abra Restore. **Verificar sem restaurar** não envia um restore nativo. **Cancelar verificação** interrompe a preparação antes do envio nativo.
5. Um restore real exige confirmação explícita do destino e da execução. Agendas e retenções não são gerenciadas pelo motor.

A expiração do Trial bloqueia novas operações; observação e cancelamento ficam disponíveis. Nenhum backup é excluído pela expiração.
