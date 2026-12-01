"""Thin, recovery-only HA panel. No catalog, connectors or primary engine."""
from pathlib import Path
from homeassistant.components import frontend,panel_custom
from homeassistant.components.http import StaticPathConfig
DOMAIN='cloudpelizzon_backup'
async def setup_receiver(hass,entry):
    if not hass.data.get(DOMAIN+'_receiver_static'):
        await hass.http.async_register_static_paths([StaticPathConfig('/cloudpelizzon_backup_receiver_static',str(Path(__file__).resolve().parent/'assets/frontend'),False)])
        hass.data[DOMAIN+'_receiver_static']=True
    await panel_custom.async_register_panel(hass,webcomponent_name='cloudpelizzon-backup-receiver147',frontend_url_path='cloudpelizzon-backup',sidebar_title='CP-Backup · Recuperação',sidebar_icon='mdi:backup-restore',module_url='/cloudpelizzon_backup_receiver_static/receiver.js?v=0.14.7',require_admin=True)
    hass.data[DOMAIN]={'receiver_only':True,'entry':entry}
    return True
