"""Read-only Drive metadata evidence. Never transfers, creates or deletes archives."""
import copy
import re
from datetime import datetime, timezone, timedelta

METHOD = 'google_drive_api_sha256'


def utc(value):
    out = datetime.fromisoformat(value)
    if out.tzinfo is None:
        raise ValueError('timezone_required')
    return out.astimezone(timezone.utc)


def same_evidence(old, new, now):
    try:
        a, b = old['destination_evidence'], new['destination_evidence']
        return (old.get('method') == 'sha256_copy_match'
                and all(old.get(k) == new.get(k) for k in ('provider_copy_id', 'validated_bytes', 'source_sha256', 'destination_sha256'))
                and all(a.get(k) == b.get(k) for k in ('method', 'provider_file_id', 'provider_sha256', 'provider_size', 'folder_id', 'connection_id'))
                and now - timedelta(hours=24) < utc(old['validated_at']) <= now)
    except (KeyError, TypeError, ValueError):
        return False


def plan(catalog, connection, files, now=None):
    """Return only copy-record changes backed by real API hashes and independent reads."""
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None or not isinstance(files, list) or len(files) > 10000:
        raise ValueError('invalid_inventory')
    if connection.get('provider') != 'google_drive' or connection.get('enabled') is not True:
        raise ValueError('inactive_connection')
    folder = connection.get('selection', {}).get('folder_id')
    if not isinstance(folder, str) or not re.fullmatch(r'[\w-]{5,160}', folder) or not connection.get('id'):
        raise ValueError('invalid_connection_binding')
    destinations = [d for d in catalog['destinations'] if d.get('native_current') and d.get('provider_kind') == 'google_drive_addon']
    if len(destinations) != 1:
        raise ValueError('ambiguous_drive_destination')
    dest = destinations[0]
    copies = [c for c in catalog['copies'] if c.get('native_current')]
    targets = [c for c in copies if c['destination_id'] == dest['id'] and c.get('availability') == 'catalogued']
    updates, waiting, used = [], {}, set()
    at = now.isoformat()
    for c in targets:
        refs = []
        for r in copies:
            p = r.get('read_verification') or {}
            try:
                valid = (r['destination_id'] != c['destination_id'] and r['id'] != c['id']
                         and r['point_id'] == c['point_id'] and r.get('provider_copy_id') == c.get('provider_copy_id')
                         and r.get('availability') == 'catalogued' and p.get('method') == 'sha256_full_read'
                         and p.get('provider_copy_id') == c.get('provider_copy_id')
                         and type(c.get('stored_bytes')) is int and c['stored_bytes'] > 0
                         and r.get('stored_bytes') == c['stored_bytes'] == p.get('validated_bytes')
                         and now - timedelta(days=7) < utc(p['validated_at']) <= now
                         and bool(re.fullmatch('[0-9a-f]{64}', p.get('sha256', ''))))
            except (KeyError, TypeError, ValueError):
                valid = False
            if valid:
                refs.append(r)
        hashes = {r['read_verification']['sha256'] for r in refs}
        reason = 'reference_missing' if not refs else 'references_disagree' if len(hashes) != 1 else None
        matches = []
        if reason is None:
            sha = next(iter(hashes))
            for f in files:
                try:
                    size = int(f['size'])
                except (KeyError, TypeError, ValueError):
                    continue
                if (not f.get('trashed') and isinstance(f.get('id'), str) and f['id']
                        and f.get('mimeType') != 'application/vnd.google-apps.folder'
                        and folder in f.get('parents', []) and size == c['stored_bytes']
                        and f.get('sha256Checksum') == sha):
                    matches.append(f)
            if len(matches) != 1:
                reason = 'remote_hash_missing_or_changed' if not matches else 'remote_ambiguous'
        if reason:
            waiting[c['id']] = reason
            old = c.get('copy_verification') or {}
            evidence = old.get('destination_evidence') or {}
            # A successful API inventory can disprove this verifier's old evidence.
            # Temporary authorization/network failures never reach this function.
            if evidence.get('method') == METHOD and evidence.get('connection_id') == connection['id'] and not c.get('read_verification'):
                changed = copy.deepcopy(c)
                changed.pop('copy_verification', None)
                changed['integrity'] = 'not_verified'
                changed['verification_attempt'] = {'at': at, 'status': 'pending', 'message': 'Google Drive: ' + reason}
                updates.append({'record': changed, 'kind': 'invalidated'})
            continue
        f = matches[0]
        if f['id'] in used:
            raise ValueError('file_reused_across_points')
        used.add(f['id'])
        proof = {'method': 'sha256_copy_match', 'provider_copy_id': c['provider_copy_id'],
                 'validated_bytes': c['stored_bytes'], 'source_sha256': sha, 'destination_sha256': sha,
                 'validated_at': at, 'matched_copy_ids': sorted(r['id'] for r in refs), 'restoration_tested': False,
                 'destination_evidence': {'method': METHOD, 'identity_binding': 'unique_sha256_and_size_to_independent_full_reads',
                    'provider_file_id': f['id'], 'provider_sha256': sha, 'provider_size': c['stored_bytes'],
                    'folder_id': folder, 'connection_id': connection['id'], 'validated_at': at}}
        if same_evidence(c.get('copy_verification') or {}, proof, now) and c.get('integrity') == 'passed':
            continue
        changed = copy.deepcopy(c)
        changed.update(copy_verification=proof, integrity='passed', verification_attempt={
            'at': at, 'status': 'checksum_matched', 'message': 'SHA-256 remoto corresponde a leitura integral independente; restauracao nao testada'})
        updates.append({'record': changed, 'kind': 'verified'})
    return {'updates': updates, 'waiting': waiting, 'targets': len(targets), 'matched': len(used)}
