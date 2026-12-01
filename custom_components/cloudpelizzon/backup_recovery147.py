"""Public recovery onboarding; it never grants a second full module."""
import asyncio,base64,hashlib,http.client,io,json,os,platform,re,secrets,ssl,sysconfig,tarfile,time
from pathlib import Path
import voluptuous as vol
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from homeassistant.components import websocket_api
from .backup_activation147 import write
from .backup_loader147 import canonical,safe,DOMAIN
from .backup_host147 import hardware_fingerprint
from .compiled_release628 import PUBLIC_KEY
COMMAND='cloudpelizzon/backup/recovery'
RECEIVER_DOMAIN=b'CP-BACKUP-RECEIVER147-V1\n'
OPS={'recovery.receive','recovery.verify','recovery.restore','recovery.observe','recovery.cancel'}

def local_identity(root,context):
 root=safe(root);root.mkdir(mode=0o700,parents=True,exist_ok=True);identity=root/'identity.json';key=root/'installation.key'
 expected={'core_id':context['core_id'],'installation_id':context['trial_id']}
 if identity.exists():
  if json.loads(identity.read_bytes())!=expected:raise PermissionError('existing_identity_preserved')
 elif key.exists() or (root/'installed627.json').exists():raise PermissionError('existing_identity_required')
 else:write(identity,canonical(expected))
 if not key.exists():
  if (root/'installed627.json').exists():raise PermissionError('existing_compiled_key_required')
  write(key,Ed25519PrivateKey.generate().private_bytes_raw())
 return Ed25519PrivateKey.from_private_bytes(key.read_bytes()).public_key().public_bytes_raw().hex()

def remote(request):
 c=http.client.HTTPSConnection('portal.cloudpelizzon.com.br',context=ssl.create_default_context(),timeout=45)
 try:
  raw=canonical(request)
  if len(raw)>65536:raise ValueError('Código muito grande.')
  c.request('POST','/custom/cloudpelizzon/backup_recovery147.php',raw,{'Content-Type':'application/json'})
  response=c.getresponse();body=response.read(90000001)
  if response.status!=200 or len(body)>90000000:raise PermissionError('receiver_authorization_unavailable')
  return json.loads(body)
 finally:c.close()

def signed(context,operation,data):
 return context['client']._sign({'protocol':'cp.backup.recovery147.v1','operation':operation,'installation_id':context['trial_id'],'nonce':secrets.token_hex(32),'timestamp':int(time.time()),'data':data})

def install_receiver(root,context,response):
 from .backup_installer147 import RELEASE
 root=safe(root);packet=response['package'];m=packet['manifest'];pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC_KEY))
 pub.verify(base64.b64decode(packet['signature'],validate=True),DOMAIN+canonical(m))
 if (m['sku']!='CP-BACKUP' or m['entry']!='cp_backup147' or m['test_only'] or hashlib.sha256(canonical(m)).hexdigest()!=RELEASE
     or m['abi']!=sysconfig.get_config_var('SOABI') or m['architecture']!=platform.machine()):raise PermissionError('receiver_package_compatibility')
 grant=response['receiver_grant'];c=grant['claims'];pub.verify(base64.b64decode(grant['signature'],validate=True),RECEIVER_DOMAIN+canonical(c))
 own=local_identity(root,context);now=int(time.time())
 if (c['schema']!='cp.backup.receiver147.v1' or c['edition']!='recovery' or c['sku']!='CP-BACKUP' or c['receiver_id']!=context['trial_id'] or c['receiver_core_id']!=context['core_id']
     or c['receiver_public_key']!=own or c['hardware_fingerprint']!=hardware_fingerprint() or set(c['operations'])!=OPS
     or not c['issued_at']<=now+30 or not now<c['expires_at']<=c['issued_at']+86400):raise PermissionError('receiver_entitlement_binding')
 if (root/'CP-BACKUP/license.json').exists():raise PermissionError('full_primary_cannot_be_receiver')
 archive=base64.b64decode(response['archive_base64'],validate=True)
 if len(archive)>67108864 or hashlib.sha256(archive).hexdigest()!=m['archive_sha256']:raise PermissionError('receiver_archive_integrity')
 expected={entry+'.'+m['abi']+'.so' for entry in ('cp_backup147','cp_backup_motor147')}
 if set(m['files'])!=expected:raise PermissionError('receiver_package_files')
 files={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz') as tar:
  for member in tar:
   if not member.isfile() or member.name not in expected or member.name in files or member.size>268435456:raise PermissionError('receiver_archive_path')
   raw=tar.extractfile(member).read()
   if not raw.startswith(b'\x7fELF') or hashlib.sha256(raw).hexdigest()!=m['files'][member.name]:raise PermissionError('receiver_binary_integrity')
   files[member.name]=raw
 if set(files)!=expected:raise PermissionError('receiver_archive_incomplete')
 version=hashlib.sha256(canonical(m)).hexdigest();folder=safe(root/'libraries/CP-BACKUP'/version);folder.mkdir(parents=True,mode=0o700,exist_ok=True)
 for name,raw in files.items():
  f=folder/name
  if f.exists() and f.read_bytes()!=raw:raise PermissionError('immutable_binary_changed')
  if not f.exists():write(f,raw)
 write(folder/'manifest.json',canonical(packet));(root/'CP-BACKUP').mkdir(mode=0o700,exist_ok=True)
 write(root/'CP-BACKUP/recovery-license.json',canonical(grant))
 marker=root/'installed627.json';state=json.loads(marker.read_bytes()) if marker.exists() else {'schema':'cp.native.installed627.v1','modules':{}}
 state['modules']['CP-BACKUP']={'version':version,'folder':str(Path('libraries/CP-BACKUP')/version),'public_key':PUBLIC_KEY,'test_only':False,'role':'receiver'};write(marker,canonical(state))
 return {'installed':True,'receiver_only':True,'trial_started':False,'expires_at':c['expires_at'],'principal_id':c['principal_id']}

def receiver_status(root,context=None):
 root=safe(root);path=root/'CP-BACKUP/recovery-license.json'
 if not path.is_file():return None
 packet=json.loads(path.read_bytes());claims=packet['claims']
 Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC_KEY)).verify(base64.b64decode(packet['signature'],validate=True),RECEIVER_DOMAIN+canonical(claims))
 identity=json.loads((root/'identity.json').read_bytes());key=Ed25519PrivateKey.from_private_bytes((root/'installation.key').read_bytes())
 if (claims.get('schema')!='cp.backup.receiver147.v1' or claims.get('edition')!='recovery' or claims.get('sku')!='CP-BACKUP'
     or identity!={'core_id':claims['receiver_core_id'],'installation_id':claims['receiver_id']}
     or context and identity!={'core_id':context['core_id'],'installation_id':context['trial_id']}
     or key.public_key().public_bytes_raw().hex()!=claims['receiver_public_key']
     or claims['hardware_fingerprint']!=hardware_fingerprint() or set(claims['operations'])!=OPS):raise PermissionError('receiver_identity_invalid')
 now=int(time.time())
 if claims['expires_at']<now+3600:
  body={'protocol':'cp.backup.recovery147.v1','operation':'renew','grant':packet,'nonce':secrets.token_hex(32),'timestamp':now,'hardware_fingerprint':hardware_fingerprint()}
  body['signature']=key.sign(RECEIVER_DOMAIN+canonical(body)).hex()
  try:
   renewed=remote(body)['receiver_grant'];new=renewed['claims']
   Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC_KEY)).verify(base64.b64decode(renewed['signature'],validate=True),RECEIVER_DOMAIN+canonical(new))
   if any(new.get(k)!=claims[k] for k in ('receiver_id','receiver_core_id','receiver_public_key','hardware_fingerprint','principal_id','customer_binding','revision')):raise PermissionError('receiver_renewal_identity')
   write(path,canonical(renewed));claims=new
  except Exception:pass
 return {'active':claims['issued_at']<=now+30 and now<claims['expires_at']<=claims['issued_at']+86400,'expires_at':claims['expires_at'],'principal_id':claims['principal_id'],'receiver_only':True}

def execute(root,context,operation,code):
 if sysconfig.get_config_var('SOABI')!='cpython-314-x86_64-linux-musl' or platform.machine()!='x86_64':raise ValueError('O destino requer HA OS/Supervised amd64 e Python 3.14.')
 host=hardware_fingerprint();own=local_identity(root,context);pending=root/'pending-receiver147.json'
 if operation=='status':return receiver_status(root,context) or {'active':False,'receiver_only':False}
 if operation=='challenge':
  if (root/'CP-BACKUP/license.json').exists():raise ValueError('Um HA principal não pode ser configurado como destino limitado.')
  request=json.loads(pending.read_bytes()) if pending.exists() else None
  if not request or int(time.time())-request['timestamp']>540:
   request=signed(context,'challenge',{'hardware_fingerprint':host,'installation_public_key':own,'abi':sysconfig.get_config_var('SOABI'),'architecture':platform.machine()});write(pending,canonical(request))
  return {'code':'cpbackup-receiver147:'+base64.urlsafe_b64encode(canonical(request)).decode(),'expires_at':request['timestamp']+600}
 if operation=='authorize':
  if not code.startswith('cpbackup-receiver147:') or len(code)>16000:raise ValueError('Cole o código gerado no HA de destino.')
  receiver=json.loads(base64.urlsafe_b64decode(code.split(':',1)[1]));return remote(signed(context,'authorize',{'receiver':receiver,'hardware_fingerprint':host}))
 if operation in ('publish_pair','fetch_pair'):
  data={'hardware_fingerprint':host}
  if operation=='publish_pair':data['enrollment']=code
  return remote(signed(context,operation,data))
 if operation=='revoke':return remote(signed(context,'revoke',{'hardware_fingerprint':host}))
 if operation=='accept':
  if not pending.exists():raise ValueError('Gere primeiro o código deste destino.')
  challenge=json.loads(pending.read_bytes())
  if challenge['data']['hardware_fingerprint']!=host or challenge['data']['installation_public_key']!=own:raise PermissionError('receiver_pending_identity_changed')
  response=remote(signed(context,'accept',{'challenge_nonce':challenge['nonce'],'hardware_fingerprint':host,'installation_public_key':own}))
  return response if response.get('pending') else install_receiver(root,context,response)
 raise ValueError('Operação de recuperação inválida.')

def register(hass,context):
 lock=asyncio.Lock();closed=False;root=Path(hass.config.path('.storage/cloudpelizzon_compiled627'))
 @websocket_api.websocket_command({vol.Required('type'):COMMAND,vol.Required('operation'):vol.In(('challenge','authorize','accept','revoke','publish_pair','fetch_pair','status')),vol.Optional('code',default=''):str,vol.Required('confirmed'):bool})
 @websocket_api.async_response
 async def dispatch(hass,connection,message):
  user=connection.user
  try:
   async with lock:
    if closed or not message['confirmed'] or not user or not user.is_active or not user.is_admin or await hass.auth.async_get_user(user.id) is not user:raise PermissionError('administrator_required')
    result=await hass.async_add_executor_job(execute,root,context,message['operation'],message['code'])
    if message['operation']=='accept' and result.get('installed'):
     from .backup_installer147 import prepare_component
     from homeassistant.requirements import async_process_requirements
     await hass.async_add_executor_job(prepare_component,hass.config.config_dir)
     try:
      await async_process_requirements(hass,'cloudpelizzon_backup',['reportlab==4.4.9'],is_built_in=False)
      flow=await hass.config_entries.flow.async_init('cloudpelizzon',context={'source':'import'},data={'_cloudpelizzon_module804':'backup','receiver_only':True})
      result['core_restart_required']=flow.get('type') not in ('create_entry','abort')
      if flow.get('type')=='abort' and flow.get('reason')=='already_configured':
       entries=[e for e in hass.config_entries.async_entries('cloudpelizzon') if e.data.get('_cloudpelizzon_module804')=='backup']
       if len(entries)==1:
        entry=entries[0];hass.config_entries.async_update_entry(entry,data={**entry.data,'receiver_only':True});await hass.config_entries.async_reload(entry.entry_id)
        result['core_restart_required']=not hass.data.get('cloudpelizzon_backup',{}).get('receiver_only')
     except Exception:result['core_restart_required']=True

  except ValueError as error:connection.send_error(message['id'],'receiver_input',str(error))
  except Exception:connection.send_error(message['id'],'receiver_authorization_unavailable','Não foi possível autorizar este destino. Confira o mesmo cliente, o principal ativo, o limite de um destino e a validade do código. Nenhum Trial adicional foi iniciado.')
  else:connection.send_result(message['id'],result)
 websocket_api.async_register_command(hass,dispatch)
 def close():
  nonlocal closed
  closed=True;registry=hass.data.get(websocket_api.DOMAIN,{})
  if COMMAND in registry and registry[COMMAND][0] is dispatch:registry.pop(COMMAND)
 return close
