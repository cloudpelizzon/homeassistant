"""Release hook: use the existing licensed Backup runtime and Google OAuth session."""
import asyncio
import copy
from datetime import datetime, timezone, timedelta
from .drive_evidence859 import plan


async def async_setup_drive_validation(hass, entry, native_verify):
    if entry.data.get('kind') == 'google_drive_oauth':
        return
    from homeassistant.helpers.event import async_track_time_interval
    from homeassistant.components.backup import async_get_manager
    from .backup_google_recovery858 import AddonAPI
    from homeassistant.helpers.storage import Store
    domain = 'cloudpelizzon_backup'
    runtime = hass.data[domain]
    if runtime.get('drive_validation859_registered'):
        return
    runtime['drive_validation859_registered'] = True
    store = Store(hass, 1, domain + '.drive_validation859', private=True, atomic_writes=True)
    running = False
    closed = False
    task = None

    def busy():
        guard = hass.states.get('sensor.cp_noc_backup_guard')
        return (str(async_get_manager(hass).state) != 'idle'
                or runtime['verifier'].state.get('current') is not None
                or bool(guard and guard.state in ('local_copy', 'repairing', 'retrying')))

    def upload_busy():
        api = AddonAPI()
        api.connect()
        data = api.read('/getstatus')
        return bool(data.get('syncing') or data.get('ignore_sync_error'))

    async def tick(_now=None):
        nonlocal running
        if running or closed:
            return
        running = True
        result = {'checked_at': datetime.now(timezone.utc).isoformat()}
        try:
            await hass.async_add_executor_job(native_verify, 'CP-BACKUP')
            if busy() or await hass.async_add_executor_job(upload_busy):
                result['state'] = 'deferred_backup_active'
                return
            connections = [c for c in runtime['connections'].manager.public()
                           if c.get('provider') == 'google_drive' and c.get('enabled') is True]
            if len(connections) != 1:
                result['state'] = 'connection_missing_or_ambiguous'
                return
            connection = connections[0]
            observation = await runtime['connections'].discover_saved(connection['id'])
            if busy() or closed:
                result['state'] = 'deferred_backup_active'
                return
            async with runtime['lock']:
                catalog = runtime['catalog']
                snapshot = await hass.async_add_executor_job(catalog.snapshot)
                changes = plan(snapshot, connection, observation['resources']['files'])
                applied = invalidated = 0
                for item in changes['updates'][:32]:
                    if closed or busy():
                        break
                    await hass.async_add_executor_job(native_verify, 'CP-BACKUP')
                    draft = item['record']
                    current = await hass.async_add_executor_job(catalog.get, 'copies', draft['id'])
                    if any(current.get(k) != draft.get(k) for k in ('revision', 'destination_id', 'point_id', 'provider_copy_id', 'stored_bytes', 'native_current')):
                        continue
                    # Native Catalog.save records the revision and accepts only copy metadata.
                    await hass.async_add_executor_job(catalog.save, 'copies', draft, current['revision'])
                    applied += item['kind'] == 'verified'
                    invalidated += item['kind'] == 'invalidated'
            result.update(state='checked', targets=changes['targets'], matched=changes['matched'],
                          waiting=len(changes['waiting']), updated=applied, invalidated=invalidated)
            # No force request: the existing verifier recomputes its summary on its normal cycle.
        except Exception as exc:
            result.update(state='unavailable', error_type=type(exc).__name__)
        finally:
            runtime['drive_validation859'] = result
            try:
                await store.async_save(result)
            finally:
                running = False

    def launch(_now=None):
        nonlocal task
        if not closed and (task is None or task.done()):
            task = hass.async_create_background_task(tick(), 'CP-Backup Drive checksum validation')

    def stop():
        nonlocal closed
        closed = True
        runtime.pop('drive_validation859_registered', None)
        if task is not None and not task.done():
            task.cancel()

    entry.async_on_unload(async_track_time_interval(hass, launch, timedelta(minutes=5)))
    entry.async_on_unload(stop)
    launch()
