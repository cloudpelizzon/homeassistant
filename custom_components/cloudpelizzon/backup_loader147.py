"""Public native-library loader: verify before executing any C initializer."""
import os, base64, hashlib, importlib, importlib.util, json, platform, re, sys, sysconfig, threading, time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey, Ed25519PrivateKey
DOMAIN = b'CP-NATIVE-PACKAGE627-V1\n'
ENTITLEMENT = b'CP-COMPILED-ENTITLEMENT627-V1\n'
ENTRIES = {'CP-BACKUP': 'cp_backup147'}
LOCK = threading.RLock()
VERIFIED_MODULES = {}

def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()

def safe(path):
    path = Path(path).absolute()
    if any((p.is_symlink() for p in (path, *path.parents))):
        raise PermissionError('native_path_alias')
    return path

def package_folder(state_root, *, public_key):
    root = safe(state_root)
    marker = safe(root / 'installed627.json')
    if marker.exists():
        state = json.loads(marker.read_bytes())
        if state['schema'] != 'cp.native.installed627.v1':
            raise PermissionError('native_installation_marker_invalid')
        record = state['modules'].get('CP-BACKUP')
        if record is not None:
            version = record['version']
            if not re.fullmatch('[a-f0-9]{64}', version) or record['public_key'] != public_key or record['test_only'] is not False:
                raise PermissionError('backup_installation_marker_invalid')
            folder = safe(root / 'libraries' / 'CP-BACKUP' / version)
            declared=Path(record['folder'])
            relative=Path('libraries')/'CP-BACKUP'/version
            if declared.is_absolute():
                # Core writes /config while the app maps the same tree at /homeassistant.
                mapped=Path('/config/.storage/cloudpelizzon_compiled627')/relative
                if safe(declared)!=folder and not (str(root)=='/homeassistant/.storage/cloudpelizzon_compiled627' and declared==mapped):
                    raise PermissionError('backup_installation_folder_invalid')
            elif declared!=relative:
                raise PermissionError('backup_installation_folder_invalid')
            packet = json.loads(safe(folder / 'manifest.json').read_bytes())
            if hashlib.sha256(canonical(packet['manifest'])).hexdigest() != version:
                raise PermissionError('backup_installation_digest_invalid')
            return folder
    return safe(root / 'CP-BACKUP' / 'package')

class Namespace:

    def __init__(self, folder, *, sku, public_key, state_root, allow_test=False, entry=None, observe_only=False, receiving=False):
        self.folder = safe(folder)
        self.sku = sku
        self.closed = True
        packet = json.loads((self.folder / 'manifest.json').read_bytes())
        m = packet['manifest']
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key)).verify(base64.b64decode(packet['signature'], validate=True), DOMAIN + canonical(m))
        if m['schema'] != 'cp.native.package627.v1' or m['sku'] != sku or m['entry'] != ENTRIES[sku] or (m['abi'] != sysconfig.get_config_var('SOABI')) or (m['architecture'] != platform.machine()):
            raise PermissionError('native_package_compatibility')
        if m['test_only'] and (not allow_test):
            raise PermissionError('test_package_not_commercial')
        expected = {entry + '.' + m['abi'] + '.so' for entry in ('cp_backup147','cp_backup_motor147')}
        if set(m['files']) != expected:
            raise PermissionError('backup_native_libraries_required')
        for name, digest in m['files'].items():
            if Path(name).name != name or not re.fullmatch('[a-f0-9]{64}', digest):
                raise PermissionError('native_file_name')
            binary = safe(self.folder / name)
            if binary.stat().st_size > 268435456 or hashlib.sha256(binary.read_bytes()).hexdigest() != digest:
                raise PermissionError('native_binary_integrity')
        selected = entry or m['entry']
        if selected not in ('cp_backup147','cp_backup_motor147') or observe_only and selected != 'cp_backup_motor147':
            raise PermissionError('backup_entry_scope')
        binary = safe(self.folder / (selected + '.' + m['abi'] + '.so'))
        digest = m['files'][binary.name]
        if receiving and selected!='cp_backup_motor147':raise PermissionError('receiver_cannot_load_full_module')
        state = safe(state_root)
        grant = json.loads((state / sku / ('recovery-license.json' if receiving else 'license.json')).read_bytes())
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key)).verify(base64.b64decode(grant['signature'], validate=True), (b'CP-BACKUP-RECEIVER147-V1\n' if receiving else ENTITLEMENT) + canonical(grant['claims']))
        from .backup_access147 import validate_backup_access
        claims = grant['claims']
        identity = json.loads((state / 'identity.json').read_bytes())
        from .backup_host147 import hardware_fingerprint
        prefix = 'receiver_' if receiving else ''
        expected_identity={'core_id':claims.get('receiver_core_id' if receiving else 'core_id'),'installation_id':claims.get('receiver_id' if receiving else 'installation_id')}
        if identity!=expected_identity or claims.get('sku')!=sku:raise PermissionError('backup_identity_binding')
        now=int(time.time());expiry=claims.get('expires_at')
        if (type(claims.get('issued_at')) is not int or claims['issued_at']>now+30 or expiry is not None and (type(expiry) is not int or not observe_only and now>=expiry)):
            raise PermissionError('backup_entitlement_time')
        if receiving:
            if (claims.get('schema')!='cp.backup.receiver147.v1' or claims.get('edition')!='recovery'
                    or expiry is None or expiry>claims['issued_at']+86400
                    or set(claims.get('operations',[]))!={'recovery.receive','recovery.verify','recovery.restore','recovery.observe','recovery.cancel'}):
                raise PermissionError('receiver_scope_invalid')
            host=claims.get('hardware_fingerprint');local_public=claims['receiver_public_key']
        else:
            if claims.get('schema')!='cp.compiled.entitlement627.v1' or type(claims.get('not_before')) is not int or claims['not_before']>now:raise PermissionError('backup_entitlement_time')
            validate_backup_access(claims,claims['issued_at'] if observe_only else now)
            host=claims.get('product',{}).get('hardware_fingerprint');local_public=claims['installation_public_key']
        if host!=hardware_fingerprint():raise PermissionError('backup_hardware_identity_mismatch')
        keyfile=safe(state/'installation.key')
        if keyfile.stat().st_mode&0o077 or keyfile.stat().st_uid!=os.geteuid():raise PermissionError('backup_private_installation_key')
        key=Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes());challenge=os.urandom(32)
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(local_public)).verify(key.sign(challenge),challenge)
        with LOCK:
            current = sys.modules.get(selected)
            if current is not None:
                if not getattr(current, '__compiled__', None) or VERIFIED_MODULES.get(selected) != (current, binary, digest):
                    raise PermissionError('native_restart_required')
                self.module = current
            else:
                spec = importlib.util.spec_from_file_location(selected, binary)
                module = importlib.util.module_from_spec(spec)
                sys.modules[selected] = module
                try:
                    spec.loader.exec_module(module)
                except BaseException:
                    sys.modules.pop(selected, None)
                    raise
                if not getattr(module, '__compiled__', None):
                    raise PermissionError('native_compilation_required')
                VERIFIED_MODULES[selected] = (module, binary, digest)
                self.module = module
        self.manifest = m
        self.closed = False
        self.guard = importlib.import_module('_cp_backup_guard147')
        if not observe_only:
            self.guard.verify_receiver() if receiving else self.guard.verify(sku)

    def load(self, path):
        if self.closed or not isinstance(path, str) or (not path.endswith('.py')) or path.startswith('/') or ('..' in Path(path).parts):
            raise PermissionError('native_namespace_closed_or_path')
        name = path[:-3].replace('/', '.')
        allowed = set(self.manifest['modules'])
        if name not in allowed:
            raise PermissionError('native_module_not_in_package')
        module = importlib.import_module(name)
        if not getattr(module, '__compiled__', None):
            raise PermissionError('plaintext_engine_rejected')
        return module

    def close(self):
        self.closed = True
