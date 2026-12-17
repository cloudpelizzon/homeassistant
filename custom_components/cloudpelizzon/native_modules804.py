"""Native CloudPelizzon entries for installed modules; never grants licenses."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from homeassistant.exceptions import ConfigEntryNotReady

KEY = '_cloudpelizzon_module804'
KINDS = {'backup', 'backup_guard', 'noc_compat'}
TITLES = {'backup': 'Inteligência de Backups', 'backup_guard': 'NOC · Proteção de backups', 'noc_compat': 'NOC · Compatibilidade de pacotes'}
RUNTIMES = 'cloudpelizzon_internal_modules804'


def read_plan(hass):
    path = Path(hass.config.path('.storage/cloudpelizzon_integrations804.json'))
    if not path.is_file():
        return {}
    plan = json.loads(path.read_bytes())
    identity = json.loads(Path(hass.config.path('.storage/cloudpelizzon_core.data')).read_bytes())['data']['installation_id']
    if plan.get('schema') != 1 or plan.get('core_id') != identity:
        raise PermissionError('module_migration_identity')
    return plan


async def create_entry(flow, data):
    kind = data.get(KEY) if isinstance(data, dict) else None
    if kind not in KINDS:
        return flow.async_abort(reason='invalid_module')
    roots = [e for e in flow.hass.config_entries.async_entries('cloudpelizzon') if KEY not in e.data]
    if len(roots) != 1:
        return flow.async_abort(reason='cloudpelizzon_required')
    await flow.async_set_unique_id('module804:' + kind)
    flow._abort_if_unique_id_configured()
    payload = {KEY: kind}
    options = {}
    plan = await flow.hass.async_add_executor_job(read_plan, flow.hass)
    row = plan.get('modules', {}).get(kind, {})
    if kind != 'backup' and not row.get('enabled'):
        return flow.async_abort(reason='module_not_provisioned')
    source_id = row.get('source_entry')
    if source_id:
        old = flow.hass.config_entries.async_get_entry(source_id)
        if old is None or old.domain != 'cloudpelizzon_backup':
            return flow.async_abort(reason='migration_source_missing')
        payload = {**old.data, KEY: kind}
        options = dict(old.options)
    return flow.async_create_entry(title=TITLES[kind], data=payload, options=options)


def load_internal(hass, kind):
    plan = read_plan(hass)
    row = plan.get('modules', {}).get(kind, {})
    if not row.get('enabled'):
        raise PermissionError('internal_module_not_provisioned')
    base = Path(hass.config.path('.storage/cloudpelizzon_internal804')).resolve()
    folder = (base / kind).resolve()
    for name, digest in row['files'].items():
        path = (folder / name).resolve()
        if not path.is_relative_to(folder) or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise PermissionError('internal_module_integrity')
    name = 'cloudpelizzon_internal804_' + kind
    for cached in list(sys.modules):
        if cached == name or cached.startswith(name + '.'):
            sys.modules.pop(cached, None)
    spec = importlib.util.spec_from_file_location(name, folder / '__init__.py', submodule_search_locations=[str(folder)])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


async def setup(hass, entry):
    kind = entry.data.get(KEY)
    if kind not in KINDS:
        raise PermissionError('unknown_cloudpelizzon_module')
    roots = [e for e in hass.config_entries.async_entries('cloudpelizzon') if KEY not in e.data]
    if len(roots) != 1 or roots[0].state.value != 'loaded':
        raise ConfigEntryNotReady('Waiting for CloudPelizzon Core')
    if kind == 'backup':
        from .backup_installer147 import prepare_component
        await hass.async_add_executor_job(prepare_component, hass.config.config_dir)
        from .public_backup147.component import async_setup_entry
        ok = await async_setup_entry(hass, entry)
        module = None
    else:
        # These are private administrator-provisioned NOC adapters, not paid engines.
        if kind == 'noc_compat' and 'marketplace' not in hass.config.components:
            raise ConfigEntryNotReady('Waiting for the existing marketplace integration')
        module = await hass.async_add_executor_job(load_internal, hass, kind)
        ok = await module.async_setup(hass, {})
    if not ok:
        raise ConfigEntryNotReady('CloudPelizzon module initialization failed')
    hass.data.setdefault(RUNTIMES, {})[entry.entry_id] = (kind, module)
    return True


async def unload(hass, entry):
    kind, module = hass.data.get(RUNTIMES, {}).get(entry.entry_id, (entry.data[KEY], None))
    if kind == 'backup':
        from .public_backup147.component import async_unload_entry
        if not await async_unload_entry(hass, entry):
            return False
    elif kind == 'backup_guard':
        guard = hass.data.get(module.DOMAIN)
        if guard and guard.task and not guard.task.done():
            return False  # Never interrupt an active backup operation to tidy the UI.
        if guard:
            guard.cancel()
            hass.data.pop(module.DOMAIN, None)
        for service in ('configure_local', 'maintain'):
            hass.services.async_remove(module.DOMAIN, service)
    elif module:
        state = hass.data.pop(module.DOMAIN, {})
        for key in ('unsubscribe', 'unsubscribe_stop'):
            if state.get(key):
                state[key]()
        if module.Repository.get_repository_manifest_raw is state.get('wrapper'):
            module.Repository.get_repository_manifest_raw = state['original']
    hass.data.get(RUNTIMES, {}).pop(entry.entry_id, None)
    return True

