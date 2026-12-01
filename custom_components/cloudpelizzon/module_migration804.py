"""Pure, reversible migration of native HA registrations. Run only with Core stopped."""
from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

KEY = '_cloudpelizzon_module804'
TITLES = {'backup': 'Inteligência de Backups', 'backup_guard': 'NOC · Proteção de backups', 'noc_compat': 'NOC · Compatibilidade de pacotes'}


def migrate_document(document, internal_kinds):
    result = deepcopy(document)
    entries = result['data']['entries']
    root = [e for e in entries if e['domain'] == 'cloudpelizzon' and KEY not in e['data']]
    if len(root) != 1:
        raise ValueError('one_existing_cloudpelizzon_core_required')
    sources = [e for e in entries if e['domain'] == 'cloudpelizzon_backup']
    if len(sources) > 1 or any(e['data'].get('kind') == 'google_drive_oauth' for e in sources):
        raise ValueError('oauth_requires_separate_migration')
    for entry in sources:
        entry['domain'] = 'cloudpelizzon'
        entry['unique_id'] = 'module804:backup'
        entry['data'][KEY] = 'backup'
        entry['title'] = TITLES['backup']
        entry['version'] = 1
        entry['minor_version'] = 0
    if not any(e['domain'] == 'cloudpelizzon' and e['data'].get(KEY) == 'backup' for e in entries):
        raise ValueError('working_backup_registration_required')
    for kind in internal_kinds:
        if kind not in ('backup_guard', 'noc_compat'):
            raise ValueError('unknown_internal_module')
        if any(e['domain'] == 'cloudpelizzon' and e['data'].get(KEY) == kind for e in entries):
            continue
        template = deepcopy(root[0])
        now = datetime.now(timezone.utc).isoformat()
        template.update(entry_id=uuid4().hex, domain='cloudpelizzon', title=TITLES[kind],
                        unique_id='module804:' + kind, data={KEY: kind}, options={},
                        source='import', disabled_by=None, discovery_keys={}, subentries=[],
                        created_at=now, modified_at=now, version=1, minor_version=0)
        entries.append(template)
    retired = [e for e in entries if e['domain'] == 'cp_backup_pilot']
    if any(e['data'].get('kind') == 'google_drive_oauth' for e in retired):
        raise ValueError('pilot_oauth_requires_separate_migration')
    result['data']['entries'] = [e for e in entries if e['domain'] != 'cp_backup_pilot']
    return result
