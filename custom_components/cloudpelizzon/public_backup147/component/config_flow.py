"""Customer-owned OAuth setup using the native Home Assistant UI."""
import logging
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from . import load_module
DOMAIN='cloudpelizzon_backup'
GOOGLE_KIND='google_drive_oauth'

class BackupFlow(config_entry_oauth2_flow.AbstractOAuth2FlowHandler,domain=DOMAIN):
    DOMAIN=DOMAIN
    VERSION=1
    @property
    def logger(self):return logging.getLogger(__name__)
    @property
    def extra_authorize_data(self):
        return {'scope':'https://www.googleapis.com/auth/drive.readonly','access_type':'offline','prompt':'consent'}
    def _parent(self):
        runtime=self.hass.data.get(DOMAIN,{})
        parent=runtime.get('entry')
        if parent is None or parent.data.get('kind')==GOOGLE_KIND:
            return None
        if parent.domain==DOMAIN or (parent.domain=='cloudpelizzon' and parent.data.get('_cloudpelizzon_module804')=='backup'):
            return parent
        return None
    async def async_step_import(self,user_input):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        receiver=bool(user_input and user_input.get('receiver_only'))
        if receiver:
            from custom_components.cloudpelizzon.backup_recovery147 import receiver_status
            from pathlib import Path
            status=await self.hass.async_add_executor_job(receiver_status,Path(self.hass.config.path('.storage/cloudpelizzon_compiled627')))
            if not status or not status['active']:return self.async_abort(reason='install_from_platform')
        else:
            namespace=await self.hass.async_add_executor_job(load_module,self.hass);namespace.close()
        return self.async_create_entry(title='Inteligência de Backups',data={'receiver_only':True} if receiver else {})
    async def async_step_user(self,user_input=None):
        parent=self._parent()
        if parent is None:return self.async_abort(reason='install_from_platform')
        def check():
            namespace=load_module(self.hass)
            try:namespace.guard.verify('CP-BACKUP')
            finally:namespace.close()
        await self.hass.async_add_executor_job(check)
        self.parent_entry_id=parent.entry_id
        return await self.async_step_pick_implementation(user_input)
    async def async_step_reauth(self,entry_data):
        self.parent_entry_id=entry_data.get('parent_entry_id')
        return await self.async_step_reauth_confirm()
    async def async_step_reauth_confirm(self,user_input=None):
        if user_input is None:return self.async_show_form(step_id='reauth_confirm')
        return await self.async_step_pick_implementation()
    async def async_oauth_create_entry(self,data):
        parent=self.hass.config_entries.async_get_entry(self.parent_entry_id)
        if parent is None or self._parent() is None or parent.entry_id!=self._parent().entry_id:
            return self.async_abort(reason='backup_environment_unavailable')
        try:
            async with async_get_clientsession(self.hass).get('https://www.googleapis.com/drive/v3/about',params={'fields':'user(permissionId,emailAddress)'},headers={'Authorization':'Bearer '+data['token']['access_token']},allow_redirects=False) as response:
                if response.status!=200:return self.async_abort(reason='google_access_not_configured')
                user=(await response.json()).get('user',{})
            if not isinstance(user.get('permissionId'),str) or not user['permissionId']:raise ValueError('google_identity')
        except (OSError,TimeoutError,ValueError,KeyError):return self.async_abort(reason='google_access_not_configured')
        new={**data,'kind':GOOGLE_KIND,'parent_entry_id':parent.entry_id,'account_permission_id':user['permissionId'],'account_email':user.get('emailAddress','')}
        await self.async_set_unique_id(DOMAIN+'-google-'+parent.entry_id)
        if self.source=='reauth':
            old=self._get_reauth_entry()
            if old.data.get('account_permission_id')!=user['permissionId']:return self.async_abort(reason='wrong_google_account')
            return self.async_update_reload_and_abort(old,data=new)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title='Google Drive · CP-Backup',data=new)
