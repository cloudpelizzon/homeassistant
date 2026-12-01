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
            if safe(record['folder']) != folder:
                raise PermissionError('backup_installation_folder_invalid')
            packet = json.loads(safe(folder / 'manifest.json').read_bytes())
            if hashlib.sha256(canonical(packet['manifest'])).hexdigest() != version:
                raise PermissionError('backup_installation_digest_invalid')
            return folder
    return safe(root / 'CP-BACKUP' / 'package')

class Namespace:

    def __init__(self, folder, *, sku, public_key, state_root, allow_test=False, entry=None, observe_only=False):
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
        state = safe(state_root)
        grant = json.loads((state / sku / 'license.json').read_bytes())
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key)).verify(base64.b64decode(grant['signature'], validate=True), ENTITLEMENT + canonical(grant['claims']))
        from .backup_access147 import validate_backup_access
        claims = grant['claims']
        identity = json.loads((state / 'identity.json').read_bytes())
        if identity != {'core_id':claims.get('core_id'),'installation_id':claims.get('installation_id')} or claims.get('sku') != sku:
            raise PermissionError('backup_identity_binding')
        now = int(time.time())
        if (claims.get('schema') != 'cp.compiled.entitlement627.v1'
                or type(claims.get('issued_at')) is not int or claims['issued_at'] > now+30
                or type(claims.get('not_before')) is not int or claims['not_before'] > now):
            raise PermissionError('backup_entitlement_time')
        expiry = claims.get('expires_at')
        if expiry is not None and (type(expiry) is not int or not observe_only and now >= expiry):
            raise PermissionError('backup_entitlement_expired')
        keyfile = safe(state / 'installation.key')
        if keyfile.stat().st_mode & 0o077 or keyfile.stat().st_uid != os.geteuid():
            raise PermissionError('backup_private_installation_key')
        key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
        challenge = os.urandom(32)
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(claims['installation_public_key'])).verify(key.sign(challenge),challenge)
        validate_backup_access(claims, claims['issued_at'] if observe_only else int(time.time()))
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
        if not observe_only:self.guard.verify(sku)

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
