"""Public signed-package transport. Proprietary implementation stays in the native package."""
import asyncio,inspect,base64,hashlib,http.client,importlib.util,json,mimetypes,os,platform,secrets,sys,sysconfig,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from .public_core.projection import validate_claim
from .alexa_release53 import RELEASE
SKU='CP-ALEXA';KEY='cloudpelizzon_alexa_distribution53'
STATUS='cloudpelizzon/private_modules/status';INSTALL='cloudpelizzon/private_modules/install'
PREFIX=b'CP-NATIVE-PACKAGE627-V1\n'

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def compatible():
    if sysconfig.get_config_var('SOABI')!=RELEASE['abi'] or platform.machine()!=RELEASE['architecture']:
        raise PermissionError('alexa_platform_not_supported')
def entitlement(context):
    claim=context['client'].status();validate_claim(claim,__import__('datetime').datetime.now(__import__('datetime').timezone.utc))
    row=claim['modules'].get(SKU,{})
    if claim['installation_id']!=context['trial_id'] or not ((row.get('phase')=='licensed' and row.get('paid_confirmed') is True) or (row.get('phase')=='trial_active' and row.get('paid_confirmed') is False)):
        raise PermissionError('active_alexa_access_required')
    return row

def verify_packet(packet):
    m=packet['manifest'];raw=canonical(m)
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(RELEASE['public_key'])).verify(base64.b64decode(packet['signature'],validate=True),PREFIX+raw)
    if hashlib.sha256(raw).hexdigest()!=RELEASE['manifest_sha256'] or m['sku']!=SKU or m['release']!='0.5.3' or m['entry']!='cp_alexa53' or m['test_only'] is not False or m['abi']!=RELEASE['abi'] or m['architecture']!=RELEASE['architecture']:
        raise PermissionError('alexa_package_binding')
    name='cp_alexa53.'+RELEASE['abi']+'.so'
    if set(m['files'])!={name}:raise PermissionError('alexa_package_files')
    return m,name

def download(context,actor):
    compatible();entitlement(context)
    client=context['client'];subject=hashlib.sha256((context['trial_id']+'\n'+actor).encode()).hexdigest()
    intent={'action':'download_alexa53','subject':subject,'request_nonce':secrets.token_hex(32),'release':'0.5.3','manifest_sha256':RELEASE['manifest_sha256']}
    now=int(time.time());inner=client._sign({'installation_id':context['trial_id'],'nonce':hashlib.sha256(canonical(intent)).hexdigest(),'timestamp':now},b'CP-TRIAL-LIFECYCLE-V1\n')
    proof=client._sign({'v':1,'installation_id':context['trial_id'],'action':'status','payload':inner,'timestamp':now,'nonce':secrets.token_hex(32)},b'CP-GATEWAY-CONTROL-V1\n','signature')
    c=http.client.HTTPSConnection('portal.cloudpelizzon.com.br',timeout=45)
    try:
        c.request('POST','/custom/cloudpelizzon/alexa_skill19.php?route=package53',canonical({'intent':intent,'proof':proof}),{'Content-Type':'application/json'})
        r=c.getresponse();raw=r.read(67108865)
        if r.status!=200 or len(raw)>67108864:raise PermissionError('alexa_download_unavailable')
        value=json.loads(raw)
    finally:c.close()
    m,name=verify_packet(value['package']);binary=base64.b64decode(value['binary'],validate=True)
    if hashlib.sha256(binary).hexdigest()!=m['files'][name]:raise PermissionError('alexa_binary_integrity')
    return value['package'],name,binary

def native(hass,context,actor):
    compatible();entitlement(context)
    root=Path(hass.config.path('.storage/cloudpelizzon_alexa_packages53'))
    if any(p.is_symlink() for p in (root,*root.parents)):raise PermissionError('alexa_package_symlink')
    folder=root/RELEASE['manifest_sha256']
    if folder.is_symlink():raise PermissionError('alexa_package_symlink')
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    marker=folder/'manifest.json';name='cp_alexa53.'+RELEASE['abi']+'.so';binary=folder/name
    if marker.is_file() and binary.is_file():
        if marker.is_symlink() or binary.is_symlink() or binary.stat().st_size>50331648:raise PermissionError('alexa_package_symlink')
        packet=json.loads(marker.read_bytes());m,name=verify_packet(packet)
        if hashlib.sha256(binary.read_bytes()).hexdigest()!=m['files'][name]:raise PermissionError('alexa_binary_integrity')
    else:
        packet,name,data=download(context,actor)
        for path,raw in ((binary,data),(marker,canonical(packet))):
            if path.is_symlink():raise PermissionError('alexa_package_symlink')
            temp=path.with_name(path.name+'.'+secrets.token_hex(8));temp.write_bytes(raw);temp.chmod(0o600);os.replace(temp,path)
    existing=sys.modules.get('cp_alexa53')
    if existing is not None:
        if not getattr(existing,'__compiled__',None) or hass.data.get(KEY,{}).get('verified_module') is not existing:raise PermissionError('alexa_restart_required')
        return existing
    spec=importlib.util.spec_from_file_location('cp_alexa53',binary,submodule_search_locations=[])
    module=importlib.util.module_from_spec(spec);sys.modules['cp_alexa53']=module
    try:spec.loader.exec_module(module)
    except BaseException:sys.modules.pop('cp_alexa53',None);raise
    if not getattr(module,'__compiled__',None):raise PermissionError('alexa_native_required')
    hass.data[KEY]['verified_module']=module
    return module

async def prepare_trial(hass):
    compatible()
    state=hass.data.get(KEY)
    if not state or state['closed']:raise PermissionError('alexa_installer_unavailable')

async def trial_activated(hass):
    state=hass.data.get(KEY)
    if state and not state['closed']:return

async def register(hass,entry,context,bridge):
    from homeassistant.components import websocket_api
    from homeassistant.components.http import HomeAssistantView
    from aiohttp import web
    import probatio as vol
    registry=hass.data[websocket_api.DOMAIN];previous={n:registry[n] for n in (STATUS,INSTALL)}
    state={'closed':False,'native_close':None,'assets':{},'lock':asyncio.Lock()};hass.data[KEY]=state
    original=bridge.handle;owned={}
    async def catalog(command,args=None,*,active=False):
        result=await original(command,args,active=active)
        if command=='cloudpelizzon/core/status' and not state['closed']:
            result={**result,'modules':[{**r,'lifecycle':'developed','path':'/cloudpelizzon-alexa','license':{**r.get('license',{}),'allowed':r.get('license',{}).get('allowed',False) or (r.get('trial',{}).get('verified') is True and r['trial']['phase']=='trial_active'),'status':r.get('trial',{}).get('phase',r.get('license',{}).get('status'))}} if r.get('sku')==SKU else r for r in result.get('modules',[])]}
        return result
    bridge.handle=catalog
    async def load(actor):
        async with state['lock']:
            if state['closed']:raise PermissionError('alexa_closed')
            if state['native_close']:return
            module=await hass.async_add_executor_job(native,hass,context,actor)
            if state['closed']:raise PermissionError('alexa_closed')
            state['assets']=await hass.async_add_executor_job(module.asset_files)
            if state['closed']:raise PermissionError('alexa_closed')
            state['native_close']=await module.attach(hass,entry,context,bridge)
    state['load']=load
    async def dispatch(hass,connection,msg):
        if msg['sku']!=SKU:
            result=previous[msg['type']][0](hass,connection,msg)
            if inspect.isawaitable(result):await result
            return
        try:
            user=connection.user
            if not user or not user.is_active or not user.is_admin or state['closed']:raise PermissionError('administrator_required')
            compatible()
            await hass.async_add_executor_job(entitlement,context)
            if connection.user is not user or state['closed']:raise PermissionError('session_changed')
            if msg['type']==INSTALL:
                if msg.get('confirmed') is not True:raise PermissionError('confirmation_required')
                await load(user.id)
                if connection.user is not user or state['closed']:raise PermissionError('session_changed')
                result=registry[INSTALL][0](hass,connection,msg)
                if inspect.isawaitable(result):await result
                return
            connection.send_result(msg['id'],{'mode':'ready','can_install':True,'installed':False,'version':'0.5.3','path':'/cloudpelizzon-alexa','message':'Instalar CP-ALEXA 0.5.3 pelo canal oficial.'})
        except asyncio.CancelledError:raise
        except Exception:connection.send_error(msg['id'],'alexa_package_unavailable','Confira o acesso do modulo e a compatibilidade do Home Assistant. Seus dados foram preservados.')
    class Assets(HomeAssistantView):
        url='/api/cloudpelizzon/alexa/assets/{path:.*}';name='api:cloudpelizzon:alexa:assets53';requires_auth=False
        async def get(self,request,path):
            current=hass.data.get(KEY);data=current.get('assets',{}).get(path) if current and not current['closed'] else None
            if data is None:raise web.HTTPNotFound()
            return web.Response(body=data,content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream',headers={'Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'})
    if not hass.data.get(KEY+'_view'):
        hass.http.register_view(Assets());hass.data[KEY+'_view']=True
    for name in (STATUS,INSTALL):
        schema={vol.Required('type'):name,vol.Required('sku'):str}
        if name==INSTALL:schema[vol.Required('confirmed')]=bool
        callback=websocket_api.websocket_command(schema)(websocket_api.async_response(dispatch));registry.pop(name);websocket_api.async_register_command(hass,callback);owned[name]=callback
    # Existing installs load after a client update; never activate a Trial here.
    marker=Path(hass.config.path('.storage/cloudpelizzon_alexa1.installation'))
    if await hass.async_add_executor_job(marker.is_file):
        try:await load('startup')
        except Exception:pass
    def close():
        state['closed']=True
        if state['native_close']:state['native_close']()
        if bridge.handle is catalog:bridge.handle=original
        for n in (STATUS,INSTALL):
            if n in registry and registry[n][0] is owned[n]:registry[n]=previous[n]
        state['assets']={}
    return close
