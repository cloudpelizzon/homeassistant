"""OAuth-only facade for Backup hosted by the CloudPelizzon Core."""
from custom_components.cloudpelizzon.public_backup147.component import load_module
DOMAIN='cloudpelizzon_backup'
async def async_setup(hass,config):return True
async def async_setup_entry(hass,entry):
    parent=hass.data.get(DOMAIN,{}).get('entry')
    if entry.data.get('kind')!='google_drive_oauth':return False
    if parent is None:
        from homeassistant.exceptions import ConfigEntryNotReady
        raise ConfigEntryNotReady('Waiting for the existing Backup runtime')
    if entry.data.get('parent_entry_id')!=parent.entry_id:return False
    def check():
        namespace=load_module(hass)
        try:namespace.guard.verify('CP-BACKUP')
        finally:namespace.close()
    await hass.async_add_executor_job(check)
    from cp_backup147.connections.runtime import setup_oauth_entry
    await setup_oauth_entry(hass,entry,DOMAIN)
    return True
async def async_unload_entry(hass,entry):
    from cp_backup147.connections.runtime import unload_oauth_entry
    return await unload_oauth_entry(hass,entry,DOMAIN)
