"""Public CloudPelizzon client candidate for preprovisioned installations."""
import logging
from pathlib import Path
from homeassistant.exceptions import ConfigEntryNotReady, ConfigEntryAuthFailed
from .runtime import DOMAIN, OWNER, Runtime
from .ui_inventory import PublicInventoryMismatch
from homeassistant.helpers import config_validation as cv

LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, config):
    return True


async def async_setup_entry(hass, entry):
    from .native_modules804 import KEY, setup
    if KEY in entry.data:
        return await setup(hass, entry)

    # Legacy entries retain their entry_id, registries, options and Core store.
    # Ask for the new enrollment consent instead of deleting/recreating them.
    edge = Path(hass.config.path('.storage/cloudpelizzon_edge'))
    if not entry.data and not await hass.async_add_executor_job(edge.exists):
        raise ConfigEntryAuthFailed('legacy_enrollment_required')
    manager = Runtime(hass, entry)
    try:
        await manager.start()
    except Exception as error:
        # Never log exception text, locals, request payloads or private key data.
        frames = []
        tb = error.__traceback__
        root = Path(__file__).resolve().parent
        while tb is not None:
            try:
                relative = Path(tb.tb_frame.f_code.co_filename).resolve().relative_to(root)
            except ValueError:
                pass
            else:
                frames.append(f'{relative.as_posix()}:{tb.tb_lineno}')
            tb = tb.tb_next
        location = ' > '.join(frames) or 'external_dependency'
        detail = f'{manager.stage}; {type(error).__name__}; {location}'
        if type(error) is PublicInventoryMismatch:
            detail += f'; unexpected_public_file={error.public_detail}'
        LOGGER.error('CloudPelizzon initialization failed: %s', detail)
        raise ConfigEntryNotReady(f'CloudPelizzon initialization failed: {detail}') from None
    # Observation failure must never take module access or the Core offline.
    try:
        from .homolog_mirror import start_saved
        await start_saved(hass, entry)
    except Exception:
        LOGGER.warning('Production observation setup unavailable; Core remains active')
    return True


async def async_unload_entry(hass, entry):
    from .native_modules804 import KEY, unload
    if KEY in entry.data:
        return await unload(hass, entry)

    state = hass.data.get(DOMAIN)
    manager = state.get(OWNER) if isinstance(state, dict) else None
    if not isinstance(manager, Runtime) or manager.entry.entry_id != entry.entry_id:
        return False
    from .homolog_mirror import stop
    await stop(hass, entry, unload_platform=True)
    return await manager.unload()
