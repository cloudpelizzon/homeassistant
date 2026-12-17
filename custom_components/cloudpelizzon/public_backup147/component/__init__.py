"""Thin HA registration: no backup engine or provider implementation here."""
import os
from pathlib import Path
from custom_components.cloudpelizzon.backup_loader147 import Namespace,package_folder
from custom_components.cloudpelizzon.compiled_release628 import PUBLIC_KEY
DOMAIN='cloudpelizzon_backup'

def load_module(hass):
    root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
    os.environ['CP_COMPILED_HOME627']=str(root)
    os.environ['CP_BACKUP_ASSETS']=str(Path(__file__).resolve().parent/'assets')
    namespace=Namespace(package_folder(root,public_key=PUBLIC_KEY),sku='CP-BACKUP',public_key=PUBLIC_KEY,state_root=root)
    return namespace

async def async_setup_entry(hass,entry):
    if entry.data.get('kind')=='google_drive_oauth':
        from custom_components.cloudpelizzon.backup_oauth_entry859 import async_setup_entry as oauth_setup
        return await oauth_setup(hass,entry)
    from custom_components.cloudpelizzon.backup_recovery147 import receiver_status
    root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
    try:receiver=await hass.async_add_executor_job(receiver_status,root)
    except Exception:receiver=None
    if not (root/'CP-BACKUP/license.json').exists() and (receiver or entry.data.get('receiver_only')):
        from .receiver_panel import setup_receiver
        return await setup_receiver(hass,entry)
    try:
        namespace=await hass.async_add_executor_job(load_module,hass)
    except PermissionError as error:
        if str(error)=='native_restart_required':raise
        # A restored principal grant cannot run the full module on another host.
        # This view exposes only an authenticated recovery app; it grants no rights.
        if entry.data.get('kind')=='google_drive_oauth':raise
        from .receiver_panel import setup_receiver
        return await setup_receiver(hass,entry)
    try:
        await namespace.module.async_setup_entry(hass,entry)
    except BaseException:
        namespace.close()
        raise
    entry.async_on_unload(namespace.close)
    from custom_components.cloudpelizzon.backup_google_recovery858 import async_setup_recovery
    await async_setup_recovery(hass,entry,namespace.guard.verify)
    from custom_components.cloudpelizzon.backup_drive_validation859 import async_setup_drive_validation
    await async_setup_drive_validation(hass,entry,namespace.guard.verify)
    return True

async def async_unload_entry(hass,entry):
    if entry.data.get('kind')=='google_drive_oauth':
        from custom_components.cloudpelizzon.backup_oauth_entry859 import async_unload_entry as oauth_unload
        return await oauth_unload(hass,entry)
    if hass.data.get(DOMAIN,{}).get('receiver_only'):
        from homeassistant.components import frontend
        frontend.async_remove_panel(hass,'cloudpelizzon-backup');hass.data.pop(DOMAIN,None);return True
    from cp_backup147 import async_unload_entry
    return await async_unload_entry(hass,entry)
