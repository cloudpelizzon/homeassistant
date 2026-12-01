"""Catalog projection from signed Backup status; never grants access itself."""
from pathlib import Path
import json,os,time
from .backup_installer147 import fetch_status
from .backup_loader147 import Namespace,package_folder
from .compiled_release628 import PUBLIC_KEY


def register(hass,context,bridge):
    original=bridge.handle;closed=False;cache=None;cached_at=0
    root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
    def local():
        if not (root/'CP-BACKUP/license.json').is_file():return None
        os.environ['CP_COMPILED_HOME627']=str(root)
        namespace=Namespace(package_folder(root,public_key=PUBLIC_KEY),sku='CP-BACKUP',public_key=PUBLIC_KEY,state_root=root)
        try:return namespace.guard.verify('CP-BACKUP')
        finally:namespace.close()
    async def handle(command,args=None,*,active=False):
        nonlocal cache,cached_at
        result=await original(command,args,active=active)
        if closed or command!='cloudpelizzon/core/status':return result
        try:
            from .backup_recovery147 import receiver_status
            receiver=await hass.async_add_executor_job(receiver_status,root,context)
        except Exception:receiver=None
        if receiver:
            module={'sku':'CP-BACKUP','name':'Inteligência de Backups','path':'/cloudpelizzon-backup','description':'Destino de recuperação vinculado à licença da produção, sem Trial próprio.','lifecycle':'developed','installed':True,'local_installed':True,'recovery_only':True,'recovery_panel_ready':bool(hass.data.get('cloudpelizzon_backup')),'backup_verified':True,'backup_status':'recovery_active' if receiver['active'] else 'recovery_expired','license':{'allowed':receiver['active'],'status':'recovery','edition':'recovery','expires_at':receiver['expires_at']},'principal_id':receiver['principal_id']}
            return {**result,'modules':[*[row for row in result.get('modules',[]) if row['sku']!='CP-BACKUP'],module]}
        now=int(time.time());state='unverified';claims=None;installed=False
        try:
            claims=await hass.async_add_executor_job(local)
            if claims:
                state='trial_active' if claims['trial'] else 'licensed'
                installed=bool(hass.data.get('cloudpelizzon_backup'))
        except (PermissionError,OSError,ValueError):pass
        if not claims:
            try:
                if cache is None or now-cached_at>2:
                    cache=await hass.async_add_executor_job(fetch_status,context);cached_at=now
                if now<cache['expires_at']:state=cache['state']
            except Exception:state='unverified'
        module={'sku':'CP-BACKUP','name':'Inteligência de Backups','path':'/cloudpelizzon-backup',
            'description':'Catálogo, integridade, integrações e recuperação de backups do Home Assistant.',
            'lifecycle':'developed','installed':installed,'local_installed':installed,
            'backup_status':state,'backup_verified':state!='unverified',
            'license':{'allowed':state=='licensed','status':'licensed' if state=='licensed' else 'unverified' if state=='unverified' else 'locked',
                       'reason':None if state=='licensed' else 'not_entitled'}}
        if claims:
            module['license']['local_verified_until']=min(claims['expires_at'] or now+120,now+120)
            if claims['trial']:
                from datetime import datetime,timezone
                module['trial']={'verified':True,'phase':'trial_active','paid_confirmed':False,
                    'blocks_at':datetime.fromtimestamp(claims['expires_at'],timezone.utc).isoformat()}
        if not claims and state=='trial_active' and cache and cache.get('blocks_at'):
            module['trial']={'verified':True,'phase':'trial_active','paid_confirmed':False,'blocks_at':cache['blocks_at']}
        rows=[row for row in result.get('modules',[]) if row['sku']!='CP-BACKUP']
        return {**result,'modules':[*rows,module]}
    bridge.handle=handle
    def close():
        nonlocal closed
        closed=True
        if bridge.handle is handle:bridge.handle=original
    return close
