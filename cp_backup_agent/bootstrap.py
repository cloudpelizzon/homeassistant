"""Public launcher; recovery state stays in app data across HA configuration restore."""
import asyncio,json,os,shutil
from pathlib import Path
from public_client.backup_loader147 import Namespace,package_folder,safe,canonical
PUBLIC_KEY='335e4e4795fc6abeb24e088e701f2939280f9f9736d92ed1d5580aef99d9215e'
config=Path('/homeassistant/.storage/cloudpelizzon_compiled627')
saved=Path('/data/receiver147');receiver=saved/'CP-BACKUP/recovery-license.json'
candidate=config/'CP-BACKUP/recovery-license.json';refresh=not receiver.exists()
if receiver.exists() and candidate.is_file():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey,Ed25519PrivateKey
    import base64
    try:
        packet=json.loads(candidate.read_bytes());incoming=packet['claims'];old=json.loads(receiver.read_bytes())['claims']
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC_KEY)).verify(base64.b64decode(packet['signature'],validate=True),b'CP-BACKUP-RECEIVER147-V1\n'+canonical(incoming))
        own=Ed25519PrivateKey.from_private_bytes((config/'installation.key').read_bytes()).public_key().public_bytes_raw().hex()
        same=all(incoming[k]==old[k] for k in ('receiver_id','receiver_core_id','receiver_public_key','hardware_fingerprint','principal_id')) and own==incoming['receiver_public_key']
        root_version=json.loads((config/'installed627.json').read_bytes())['modules']['CP-BACKUP']['version']
        saved_version=json.loads((saved/'installed627.json').read_bytes())['modules']['CP-BACKUP']['version']
        refresh=same and (incoming['revision']>old['revision'] or root_version!=saved_version)
    except Exception:refresh=False
if refresh and candidate.is_file():
    # Copy only this module's verified state; never copy other engines or HA credentials.
    folder=package_folder(config,public_key=PUBLIC_KEY);packet=json.loads((folder/'manifest.json').read_bytes())
    version=__import__('hashlib').sha256(canonical(packet['manifest'])).hexdigest();target=saved/'libraries/CP-BACKUP'/version
    target.mkdir(mode=0o700,parents=True,exist_ok=True)
    for name in [*packet['manifest']['files'],'manifest.json']:
        source=safe(folder/name)
        if Path(name).name!=name:raise PermissionError('receiver_package_path')
        shutil.copyfile(source,target/name);(target/name).chmod(0o600)
    for name in ('identity.json','installation.key'):
        shutil.copyfile(safe(config/name),saved/name);(saved/name).chmod(0o600)
    (saved/'CP-BACKUP').mkdir(mode=0o700,exist_ok=True)
    marker={'schema':'cp.native.installed627.v1','modules':{'CP-BACKUP':{'version':version,'folder':'libraries/CP-BACKUP/'+version,'public_key':PUBLIC_KEY,'test_only':False,'role':'receiver'}}}
    (saved/'installed627.json').write_bytes(canonical(marker));(saved/'installed627.json').chmod(0o600)
    shutil.copyfile(config/'CP-BACKUP/recovery-license.json',receiver);receiver.chmod(0o600)
receiving=receiver.is_file();root=saved if receiving else config
os.environ['CP_COMPILED_HOME627']=str(root)
os.environ['CP_BACKUP_CLOCK']='/data/clock-backup147.sqlite3'
os.environ['CP_BACKUP_ROLE']='receiver' if receiving else 'principal'
namespace=Namespace(package_folder(root,public_key=PUBLIC_KEY),sku='CP-BACKUP',public_key=PUBLIC_KEY,state_root=root,entry='cp_backup_motor147',observe_only=True,receiving=receiving)
asyncio.run(namespace.module.main())
