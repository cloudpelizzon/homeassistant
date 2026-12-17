"""Bounded Google Drive quota recovery. Never deletes, prunes, creates, or cancels backups."""
import contextlib
import fcntl
import hashlib
import ipaddress
import json
import math
import os
from pathlib import Path
import tempfile
import time
import urllib.request

ERROR = 'drive_full'
MAX_ATTEMPTS = 3
DELAYS = (180, 600, 1800)
KEYS = ('max_backups_in_google_drive', 'max_backups_in_ha', 'delete_before_new_backup',
        'delete_after_upload', 'days_between_backups', 'confirm_multiple_deletes',
        'generational_days', 'generational_weeks', 'generational_months', 'generational_years')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def eligibility(status, settings):
    """Only retry an existing upload with exactly one slot already vacant."""
    if status.get('syncing') or status.get('ignore_sync_error'):
        return None, 'transfer_active'
    if (status.get('last_error') or {}).get('error_type') != ERROR:
        return None, 'no_quota_error'
    maximum = settings.get('max_backups_in_google_drive')
    if type(maximum) is not int or not 2 <= maximum <= 100:
        return None, 'invalid_retention'
    if settings.get('delete_before_new_backup') is not True:
        return None, 'predelete_not_authorized'
    if settings.get('delete_after_upload') is not False or settings.get('days_between_backups') != 0:
        return None, 'creation_or_local_deletion_enabled'
    if any(settings.get(k) for k in ('generational_days', 'generational_weeks', 'generational_months', 'generational_years')):
        return None, 'advanced_retention'
    source = status.get('sources', {}).get('GoogleDrive', {})
    if source.get('enabled') is not True or source.get('max') != maximum:
        return None, 'source_policy_mismatch'
    rows = status.get('backups')
    if not isinstance(rows, list):
        return None, 'inventory_unavailable'
    drive, pending = [], []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('sources'), list):
            return None, 'invalid_inventory'
        copies = row['sources']
        remote = [s for s in copies if s.get('key') == 'GoogleDrive']
        local = [s for s in copies if s.get('key') == 'HomeAssistant']
        if len(remote) > 1 or len(local) > 1:
            return None, 'duplicate_source'
        if remote:
            if remote[0].get('retained') or remote[0].get('ignored') or row.get('isPending'):
                return None, 'special_copy_policy'
            drive.append(row)
        if local and not remote and not row.get('isPending') and not row.get('ignore') and not local[0].get('ignored'):
            pending.append(row)
    if len(drive) != maximum - 1 or source.get('backups') != len(drive):
        return None, 'no_single_vacancy'
    if not drive or not pending:
        return None, 'no_existing_upload'
    for row in drive + pending:
        if not isinstance(row.get('slug'), str) or not row['slug'] or type(row.get('timestamp')) not in (int, float) or not math.isfinite(row['timestamp']):
            return None, 'invalid_copy_identity'
    oldest_remote = min(row['timestamp'] for row in drive)
    pending = [row for row in pending if row['timestamp'] > oldest_remote]
    if not pending:
        return None, 'no_newer_local_copy'
    target = max(pending, key=lambda row: row['timestamp'])
    policy = {k: settings.get(k) for k in KEYS}
    return {'cycle': digest([sorted(row['slug'] for row in drive), target['slug'], policy]),
            'copies': len(drive), 'maximum': maximum, 'target_at': target['timestamp'],
            'free_space': str(source.get('free_space', ''))[:40]}, 'eligible'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        raise ValueError('redirect_not_allowed')


class AddonAPI:
    """Uses the existing Supervisor identity inside HA; no credential is stored or returned."""
    def __init__(self):
        self.base = None
        self.identity = None

    @staticmethod
    def _read(url, headers=None):
        from urllib.parse import urlsplit
        parsed = urlsplit(url)
        if parsed.hostname == 'supervisor':
            import http.client
            import socket
            if parsed.scheme != 'http' or parsed.port not in (None, 80) or parsed.username or parsed.password or parsed.query or parsed.fragment:
                raise ValueError('invalid_supervisor_endpoint')
            socket_path = os.environ.get('SUPERVISOR_SOCKET', '')
            if not socket_path or not Path(socket_path).is_socket():
                raise ValueError('supervisor_socket_unavailable')
            conn = http.client.HTTPConnection('localhost', timeout=25)
            try:
                conn.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                conn.sock.settimeout(25)
                conn.sock.connect(socket_path)
                conn.request('GET', parsed.path, headers=headers or {})
                response = conn.getresponse()
                if response.status != 200:
                    raise ValueError('supervisor_http_' + str(response.status))
                raw = response.read(4 * 1024 * 1024 + 1)
                if len(raw) > 4 * 1024 * 1024:
                    raise ValueError('response_limit')
                return json.loads(raw)
            finally:
                conn.close()
        request = urllib.request.Request(url, headers=headers or {}, method='GET')
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=25) as response:
            raw = response.read(4 * 1024 * 1024 + 1)
            if len(raw) > 4 * 1024 * 1024:
                raise ValueError('response_limit')
            return json.loads(raw)

    def connect(self):
        headers = {'Authorization': 'Bearer ' + os.environ['SUPERVISOR_TOKEN']}
        result = self._read('http://supervisor/addons', headers)['data']
        found = [a for a in result['addons'] if a.get('slug', '').endswith('_hassio_google_drive_backup')]
        if len(found) != 1:
            raise ValueError('addon_identity_ambiguous')
        info = self._read('http://supervisor/addons/' + found[0]['slug'] + '/info', headers)['data']
        if info.get('state') != 'started':
            raise ValueError('addon_not_running')
        address = ipaddress.ip_address(info['ip_address'])
        port = info['ingress_port']
        if address.version != 4 or not address.is_private or address.is_loopback or address.is_link_local or type(port) is not int or not 1 <= port <= 65535:
            raise ValueError('invalid_internal_endpoint')
        self.base = 'http://' + str(address) + ':' + str(port)
        self.identity = digest(found[0]['slug'])

    def read(self, path):
        if path not in ('/getstatus', '/getconfig'):
            raise ValueError('read_endpoint_not_allowed')
        return self._read(self.base + path)

    def retry(self):
        # Native sync refreshes the Drive quota/catalog before attempting the pending upload.
        # Eligibility guarantees its pre-purge has no extra copy to delete before that upload.
        return self._read(self.base + '/startSync')


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.rotation-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream, ensure_ascii=True, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temporary)


def run_once(state_path, authorize, api=None, now=None):
    path = Path(state_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    now = time.time() if now is None else now
    lockpath = path.with_suffix('.lock')
    with lockpath.open('a') as lock:
        os.chmod(lockpath, 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {'state': 'already_running'}
        previous = {}
        if path.exists():
            try:
                previous = json.loads(path.read_text())
                if not isinstance(previous, dict):
                    raise ValueError()
            except (ValueError, OSError):
                return {'state': 'state_unavailable'}  # Do not erase a retry budget on corrupt state.
        api = api or AddonAPI()
        try:
            authorize()  # Existing signed native Backup guard; exceptions fail closed.
            api.connect()
            status = api.read('/getstatus')
            settings = api.read('/getconfig')['config']
            candidate, reason = eligibility(status, settings)
            if not candidate:
                result = {**previous, 'at': now, 'state': reason}
                save(path, result)
                return result
            cycle = digest([api.identity, candidate['cycle']])
            attempts = previous.get('attempts', 0) if previous.get('cycle') == cycle else 0
            if type(attempts) is not int or attempts < 0:
                return {'state': 'invalid_retry_budget'}
            if attempts >= MAX_ATTEMPTS:
                return {**previous, 'state': 'retry_limit'}
            eligible_at = previous.get('next_at', 0) if previous.get('cycle') == cycle else 0
            if type(eligible_at) not in (int, float) or now < eligible_at:
                return {**previous, 'state': 'cooldown'}
            # Repeat both observations immediately before the action; never cancel an active transfer.
            authorize()
            settings2 = api.read('/getconfig')['config']
            status2 = api.read('/getstatus')
            fresh, reason = eligibility(status2, settings2)
            if not fresh or fresh['cycle'] != candidate['cycle']:
                result = {**previous, 'at': now, 'state': 'changed_before_retry', 'reason': reason}
                save(path, result)
                return result
            result = {'at': now, 'state': 'retry_reserved', 'cycle': cycle, 'attempts': attempts + 1,
                      'next_at': now + DELAYS[attempts], 'drive_copies': candidate['copies'],
                      'retention': candidate['maximum'], 'free_space_before': candidate['free_space']}
            save(path, result)  # Reserve durably before network I/O, including timeout/restart cases.
            api.retry()
            result['state'] = 'retry_requested'
            save(path, result)
            return result
        except Exception as exc:
            # Preserve the reservation on failures; never log tokens, URLs, accounts, or raw error payloads.
            current = json.loads(path.read_text()) if path.exists() else previous
            result = {**current, 'at': now, 'state': 'unavailable', 'error_type': type(exc).__name__}
            save(path, result)
            return result


async def async_setup_recovery(hass, entry, native_verify):
    """Future releases run the same guard inside the Backup entry's lifecycle."""
    if entry.data.get('kind') == 'google_drive_oauth':
        return
    from datetime import timedelta
    from homeassistant.helpers.event import async_track_time_interval
    state_path = hass.config.path('.storage', 'cloudpelizzon_backup_google_rotation858.json')
    async def tick(_now=None):
        await hass.async_add_executor_job(run_once, state_path, lambda: native_verify('CP-BACKUP'))
    entry.async_on_unload(async_track_time_interval(hass, tick, timedelta(minutes=2)))
    hass.async_create_task(tick())


def main():
    """Production bridge for already-loaded HA versions; same module code and native guard."""
    from custom_components.cloudpelizzon.backup_loader147 import Namespace, package_folder
    from custom_components.cloudpelizzon.compiled_release628 import PUBLIC_KEY
    root = Path('/config/.storage/cloudpelizzon_compiled627')
    os.environ['CP_COMPILED_HOME627'] = str(root)
    os.environ['CP_BACKUP_ASSETS'] = '/config/custom_components/cloudpelizzon/public_backup147/component/assets'
    namespace = Namespace(package_folder(root, public_key=PUBLIC_KEY), sku='CP-BACKUP',
                          public_key=PUBLIC_KEY, state_root=root)
    try:
        result = run_once('/config/.storage/cloudpelizzon_backup_google_rotation858.json',
                          lambda: namespace.guard.verify('CP-BACKUP'))
        print(json.dumps({k: result[k] for k in ('state', 'attempts', 'drive_copies', 'retention', 'error_type') if k in result}))
    finally:
        namespace.close()


if __name__ == '__main__':
    main()
