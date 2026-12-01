"""Configure the public Core without starting or renewing module trials."""
import asyncio
import probatio
from homeassistant import config_entries
from homeassistant.core import callback
from .homolog_mirror.options import HomologOptionsFlow
from .setup import enroll_free
from .owner_profile155 import OwnerNameRequired

DOMAIN = 'cloudpelizzon'


class CloudPelizzonConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        if '_cloudpelizzon_module804' in config_entry.data:
            return ModuleOptionsFlow804()
        return HomologOptionsFlow()

    VERSION = 1
    MINOR_VERSION = 0

    async def async_step_import(self, data):
        from .native_modules804 import create_entry
        return await create_entry(self, data)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        entry = self._get_reauth_entry()
        errors = {}
        if user_input is not None:
            if user_input.get('consent') is not True:
                errors['base'] = 'consent_required'
            else:
                try:
                    data = await enroll_free(self.hass, user_input, require_existing=True)
                except asyncio.CancelledError:
                    raise
                except PermissionError:
                    errors['base'] = 'registration_rejected'
                except OwnerNameRequired:
                    errors['base'] = 'owner_name_required'
                except ValueError:
                    errors['base'] = 'identity_invalid'
                except Exception:
                    errors['base'] = 'cannot_connect'
                else:
                    return self.async_update_reload_and_abort(entry, data_updates=data)
        return self.async_show_form(step_id='reauth_confirm', data_schema=probatio.Schema({
            probatio.Required('consent', default=False): bool}), errors=errors)

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if self._async_current_entries():
            return self.async_abort(reason='already_configured')
        errors = {}
        if user_input is not None:
            if user_input.get('consent') is not True:
                errors['base'] = 'consent_required'
            else:
                try:
                    data = await enroll_free(self.hass, user_input)
                except asyncio.CancelledError:
                    raise
                except PermissionError:
                    errors['base'] = 'registration_rejected'
                except OwnerNameRequired:
                    errors['base'] = 'owner_name_required'
                except ValueError:
                    errors['base'] = 'identity_invalid'
                except Exception:
                    errors['base'] = 'cannot_connect'
                else:
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title='CloudPelizzon', data=data)
        return self.async_show_form(step_id='user', data_schema=probatio.Schema({
            probatio.Required('consent', default=False): bool}), errors=errors)


class ModuleOptionsFlow804(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        return self.async_abort(reason='not_supported')
