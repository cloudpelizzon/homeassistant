"""Public administrator installer. Backend code is delivered only as signed binaries."""
import asyncio, base64, hashlib, json, os, platform, secrets, sysconfig, time
from pathlib import Path
import voluptuous as vol
from homeassistant.components import websocket_api
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from .backup_activation147 import HTTPSActivation,install,write
from .backup_loader147 import canonical,safe
from .backup_host147 import hardware_fingerprint
from .compiled_release628 import PUBLIC_KEY
SKU='CP-BACKUP'
RELEASE='62c37c17788dfb4fb093edad40b35b7c299216139368f9524aa2a277a934acee'
HOST='portal.cloudpelizzon.com.br'
COMMAND='cloudpelizzon/backup/install'
STATUS_DOMAIN=b'CP-BACKUP-STATUS147\n'


def prepare_component(config):
    source=Path(__file__).resolve().parent/'public_backup147/component'
    destination=safe(Path(config)/'custom_components/cloudpelizzon_backup')
    if destination.exists():
        # Never overwrite a separately managed integration or its data.
        marker=destination/'.cloudpelizzon-backup147'
        if not marker.is_file():raise PermissionError('backup_existing_component_preserved')
    destination.mkdir(parents=True,exist_ok=True)
    for file in source.rglob('*'):
        if not file.is_file() or '__pycache__' in file.parts:continue
        target=safe(destination/file.relative_to(source));target.parent.mkdir(parents=True,exist_ok=True)
        write(target,file.read_bytes())
    report=destination/'assets/report_assets/template.xlsx'
    report.parent.mkdir(parents=True,exist_ok=True)
    write(report,(destination/'assets/frontend/assets/report-template-v11.xlsx').read_bytes())
    write(destination/'.cloudpelizzon-backup147',b'public-bootstrap-v1\n')


def install_backup(root,context,mode):
    root=safe(root);root.mkdir(mode=0o700,parents=True,exist_ok=True)
    identity=root/'identity.json';key_path=root/'installation.key';marker=root/'installed627.json'
    expected={'core_id':context['core_id'],'installation_id':context['trial_id']}
    if identity.exists():
        if json.loads(identity.read_bytes())!=expected:raise PermissionError('existing_identity_preserved')
    elif marker.exists() or key_path.exists():raise PermissionError('existing_identity_required')
    else:write(identity,canonical(expected))
    if not key_path.exists():
        if marker.exists():raise PermissionError('restore_existing_compiled_key')
        write(key_path,Ed25519PrivateKey.generate().private_bytes_raw())
    public=Ed25519PrivateKey.from_private_bytes(key_path.read_bytes()).public_key().public_bytes_raw().hex()
    native=context['client'];now=int(time.time())
    nested=native._sign({'installation_id':context['trial_id'],'sku':SKU,'nonce':secrets.token_hex(32),'timestamp':now},prefix=b'CP-TRIAL-V2-START\n') if mode=='trial' else None
    request=native._sign({'protocol':'cp.backup.install.v1','installation_id':context['trial_id'],'sku':SKU,'mode':mode,
        'installation_public_key':public,'manifest_sha256':RELEASE,'abi':sysconfig.get_config_var('SOABI'),
        'architecture':platform.machine(),'nonce':secrets.token_hex(32),'timestamp':now,'trial_request':nested,'hardware_fingerprint':hardware_fingerprint()})
    delivered=HTTPSActivation(HOST,path='/custom/cloudpelizzon/backup_install147.php')(request)
    response=delivered['response'];manifest=response['package']['manifest']
    if hashlib.sha256(canonical(manifest)).hexdigest()!=RELEASE:raise PermissionError('reviewed_backup_release_required')
    if response['license']['claims']['trial'] is not (mode=='trial'):raise PermissionError('backup_edition_changed')
    result=install(response,delivered['archive'],root=root,sku=SKU,public_key=PUBLIC_KEY,core_id=context['core_id'],iid=context['trial_id'])
    return {**result,'trial':response['license']['claims']['trial'],'expires_at':response['license']['claims']['expires_at']}


def fetch_status(context):
    now=int(time.time());request=context['client']._sign({'protocol':'cp.backup.status.v1','installation_id':context['trial_id'],'nonce':secrets.token_hex(32),'timestamp':now})
    # Same TLS implementation as package delivery, without requiring an archive.
    import http.client,ssl
    connection=http.client.HTTPSConnection(HOST,context=ssl.create_default_context(),timeout=12)
    try:
        connection.request('POST','/custom/cloudpelizzon/backup_status147.php',canonical(request),{'Content-Type':'application/json'})
        response=connection.getresponse();raw=response.read(16385)
        if response.status!=200 or len(raw)>16384:raise PermissionError('backup_status_unavailable')
        packet=json.loads(raw);claims=packet['claims']
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC_KEY)).verify(base64.b64decode(packet['signature'],validate=True),STATUS_DOMAIN+canonical(claims))
        if (claims['schema']!='cp.backup.status147.v1' or claims['sku']!=SKU or claims['core_id']!=context['core_id']
                or claims['installation_id']!=context['trial_id'] or claims['nonce']!=request['nonce']
                or not now-2<=claims['issued_at']<=int(time.time())<claims['expires_at'] or claims['manifest_sha256']!=RELEASE):
            raise PermissionError('backup_status_binding')
        return claims
    finally:connection.close()


def register(hass,context):
    lock=asyncio.Lock();closed=False
    root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
    @websocket_api.websocket_command({vol.Required('type'):COMMAND,vol.Required('mode'):vol.In(('paid','trial')),vol.Required('confirmed'):bool})
    @websocket_api.async_response
    async def dispatch(hass,connection,message):
        user=connection.user
        try:
            async with lock:
                if closed or not message['confirmed'] or not user or not user.is_active or not user.is_admin or await hass.auth.async_get_user(user.id) is not user:
                    raise PermissionError('active_administrator_required')
                if sysconfig.get_config_var('SOABI')!='cpython-314-x86_64-linux-musl' or platform.machine()!='x86_64':
                    raise ValueError('O pacote atual requer HA OS/Supervised em amd64 e Python 3.14. O Trial não foi iniciado.')
                if 'hassio' not in hass.config.components:
                    raise ValueError('Este módulo requer o Supervisor do Home Assistant. O Trial não foi iniciado.')
                from homeassistant.requirements import async_process_requirements
                # Resolve dependencies before the explicit activation starts the Trial.
                await async_process_requirements(hass,'cloudpelizzon_backup',['reportlab==4.4.9'],is_built_in=False)
                await hass.async_add_executor_job(prepare_component,hass.config.config_dir)
                from homeassistant.loader import async_get_integration,IntegrationNotFound
                try:
                    await async_get_integration(hass,'cloudpelizzon_backup')
                except IntegrationNotFound:
                    # HA may have scanned custom components before this bootstrap existed.
                    # Do not consume the customer's seven days while a restart is needed.
                    result={'installed':False,'prepared':True,'core_restart_required':True,'trial_started':False}
                else:
                    result=await hass.async_add_executor_job(install_backup,root,context,message['mode'])
                    result['path']='/cloudpelizzon-backup'
                    try:
                        flow=await hass.config_entries.flow.async_init('cloudpelizzon',context={'source':'import'},data={'_cloudpelizzon_module804':'backup'})
                        result['configuration_status']=flow.get('type')
                        if flow.get('type')=='abort' and flow.get('reason')=='already_configured':
                            entries=[e for e in hass.config_entries.async_entries('cloudpelizzon') if e.data.get('_cloudpelizzon_module804')=='backup']
                            if len(entries)==1:
                                entry=entries[0]
                                if entry.data.get('receiver_only'):hass.config_entries.async_update_entry(entry,data={k:v for k,v in entry.data.items() if k!='receiver_only'})
                                await hass.config_entries.async_reload(entry.entry_id)
                                result['configuration_status']='create_entry' if hass.data.get('cloudpelizzon_backup') and not hass.data['cloudpelizzon_backup'].get('receiver_only') else 'restart_required'
                    except Exception:
                        # The signed installation is committed. Preserve it and report that
                        # configuration needs attention; never claim a second activation.
                        result['configuration_status']='restart_required'
        except asyncio.CancelledError:raise
        except ValueError as exc:connection.send_error(message['id'],'backup_compatibility',str(exc))
        except Exception:
            connection.send_error(message['id'],'backup_installation_unavailable','Não foi possível instalar o Backup. Confira o vínculo desta instalação e a licença ou o Trial. O prazo existente é preservado.')
        else:connection.send_result(message['id'],result)
    websocket_api.async_register_command(hass,dispatch)
    def close():
        nonlocal closed
        closed=True
        registry=hass.data.get(websocket_api.DOMAIN,{})
        if COMMAND in registry and registry[COMMAND][0] is dispatch:registry.pop(COMMAND)
    return close
