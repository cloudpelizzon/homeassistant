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
    namespace=await hass.async_add_executor_job(load_module,hass)
    await namespace.module.async_setup_entry(hass,entry)
    entry.async_on_unload(namespace.close)
    return True

async def async_unload_entry(hass,entry):
    from cp_backup147 import async_unload_entry
    return await async_unload_entry(hass,entry)
