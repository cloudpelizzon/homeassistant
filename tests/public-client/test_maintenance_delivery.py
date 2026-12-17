import ast,asyncio,types,sys,re,json,functools,time,uuid,tempfile
from pathlib import Path
from datetime import datetime,timezone,timedelta
from collections.abc import Mapping
r=Path(__file__).resolve().parents[2]/'custom_components/cloudpelizzon'
env={};exec(compile((r/'adapters/maintenance/delivery_guard.py').read_text(encoding='utf-8'),'guard','exec'),env);QuietGuard=env['QuietGuard']
policy={'mode':'input_select.fixture_mode','visit':'input_boolean.fixture_visit','workday':'binary_sensor.fixture_workday','holiday':'input_boolean.fixture_holiday','holiday_manual':'input_boolean.fixture_holiday_manual','holiday_automatic':'input_boolean.fixture_holiday_auto','special_start':'23:05','holiday_end':'10:00'}
values={policy[k]:('Acordado' if k=='mode' else 'on' if k=='workday' else 'off') for k in ['mode','visit','workday','holiday','holiday_manual','holiday_automatic']}
class States:
 def get(self,k):return types.SimpleNamespace(state=values[k],attributes={'volume_level':.4}) if k in values else None
services={'notify.mobile_app_fixture_phone','notify.alexa_media','media_player.volume_set','script.notificar_alexa_ou_celular'}
class Services:
 def has_service(self,d,n):return d+'.'+n in services
hass=types.SimpleNamespace(states=States(),services=Services(),config=types.SimpleNamespace(time_zone='UTC'))
settings={'prefer_existing_dispatcher':False,'alexa_enabled':True,'alexa_notify_service':'alexa_media','alexa_targets':['media_player.fixture_echo_left','media_player.fixture_echo_right'],'mobile_services':['mobile_app_fixture_phone'],'quiet_start':'23:05','quiet_end':'06:00','alexa_volume':.7,'restore_volume':True}
for e in settings['alexa_targets']:values[e]='idle'
clock=[datetime(2026,12,14,12,tzinfo=timezone.utc)];guard=QuietGuard(hass,policy,settings,clock=lambda:clock[0]);available={'notify.mobile_app_fixture_phone','notify.alexa_media','media_player.volume_set'}
assert guard(available)==available
for changed,value,hour,minute in [('mode','Dormindo',12,0),('visit','on',12,0),('holiday','on',9,59),('holiday_manual','on',8,0),('workday','off',8,0),('mode','unknown',12,0)]:
 old=values[policy[changed]];values[policy[changed]]=value;clock[0]=clock[0].replace(hour=hour,minute=minute)
 assert guard(available)=={'notify.mobile_app_fixture_phone'},(changed,guard.last_reason)
 values[policy[changed]]=old
for hour,minute,blocked in [(23,5,True),(5,59,True),(6,0,False),(12,0,False)]:
 clock[0]=clock[0].replace(hour=hour,minute=minute);assert ('notify.alexa_media' not in guard(available))==blocked
values[policy['holiday']]='on';clock[0]=clock[0].replace(hour=10,minute=0);assert guard(available)==available;values[policy['holiday']]='off'
ns={'nullcontext':__import__('contextlib').nullcontext,'Mapping':Mapping,'re':re,'asyncio':asyncio,'time':time,'uuid':uuid,'functools':functools,'timedelta':timedelta}
tree=ast.parse((r/'adapters/maintenance/notifications.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[n for n in tree.body if not isinstance(n,(ast.Import,ast.ImportFrom))],type_ignores=[]),'notifications','exec'),ns)
cfg=ns['selection_permissions'](hass,settings);assert set(cfg['services'])==available;assert cfg['targets']==settings['alexa_targets'];assert cfg['volume_entities']==settings['alexa_targets'];assert not any('fixture_other' in x for x in cfg['targets'])
dispatcher=ns['selection_permissions'](hass,{**settings,'prefer_existing_dispatcher':True});assert dispatcher['services']==['script.notificar_alexa_ou_celular'];assert not dispatcher['targets']
try:ns['selection_permissions'](hass,{**settings,'alexa_targets':['media_player.not_existing']});raise AssertionError('unknown target accepted')
except ValueError:pass
# Public CI tests the transport contract with synthetic responses. Private planner
# integration can additionally be checked by explicitly providing its source path.
import os
planner_source=os.environ.get('CP_PRIVATE_NOTIFICATION_PLANNER')
if planner_source:
 source=Path(planner_source).read_text(encoding='utf-8');tree=ast.parse(source);planner={'re':re,'ZoneInfo':lambda name:timezone.utc};exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('quiet','plan')],type_ignores=[]),'planner','exec'),planner)
else:
 def contract_response(job,settings,available,states,now,zone):
  # Fixed fixture command sequence, not a copy of the private planning engine.
  phone={'service':'notify.mobile_app_fixture_phone','data':{'title':'Teste','message':'Fixture'}}
  voice={'service':'notify.alexa_media','data':{'target':['media_player.fixture_echo_left','media_player.fixture_echo_right'],'message':'Fixture','data':{'type':'announce','method':'all'}}}
  steps=[phone] if phone['service'] in available else []
  if voice['service'] in available:
   if not job['test_mode']:
    steps.extend([{'service':'media_player.volume_set','data':{'entity_id':['media_player.fixture_echo_left','media_player.fixture_echo_right'],'volume_level':.7}},{'wait':1}])
   steps.append(voice)
   if not job['test_mode']:
    steps.append({'wait':15})
    steps.extend({'service':'media_player.volume_set','data':{'entity_id':target,'volume_level':.4}} for target in ['media_player.fixture_echo_left','media_player.fixture_echo_right'])
  return steps
 planner={'plan':contract_response}
job={'title':'Teste','message':'Teste de destinos','code':'MAN-TEST','policy':{'mobile_enabled':True,'alexa_enabled':True},'test_mode':True}
clock[0]=clock[0].replace(hour=12);steps=planner['plan'](job,settings,guard(available),{},clock[0],'UTC');assert [s['service'] for s in steps]==['notify.mobile_app_fixture_phone','notify.alexa_media'];assert steps[1]['data']['target']==settings['alexa_targets']
values[policy['mode']]='Dormindo';steps=planner['plan'](job,settings,guard(available),{},clock[0],'UTC');assert [s['service'] for s in steps]==['notify.mobile_app_fixture_phone'];values[policy['mode']]='Acordado'
# Runtime test: silence is decided once for each job; restore volume for an in-progress announcement.
pkg=types.ModuleType('qa');pkg.__path__=[];sys.modules['qa']=pkg
ledger=types.ModuleType('qa.ledger');ledger.secure_db=lambda p:Path(p);sys.modules['qa.ledger']=ledger
receipt=types.ModuleType('qa.receipt');receipt.AUTHORITY=b'test';receipt.verify=lambda *args:False;sys.modules['qa.receipt']=receipt
module=types.ModuleType('qa.notification_relay');module.__package__='qa';exec(compile((r/'adapters/maintenance/notification_relay.py').read_text(encoding='utf-8'),'relay','exec'),module.__dict__)
async def relay_test():
 with tempfile.TemporaryDirectory(dir=r) as d:
  calls=[];queue=[{'id':'a'*32,'steps':None,'index':0},{'id':'c'*32,'steps':None,'index':0}]
  async def execute(args,rid):
   current=queue[0] if queue else None
   if args['stage']=='claim':
    if current is None:return {'command':None,'pending':0}
    if current['steps'] is None:current['steps']=planner['plan']({**job,'test_mode':False},settings,set(args['available_services']),args['states'],clock[0],'UTC')
    step=current['steps'][current['index']]
    if 'wait' in step:
     current['index']+=1;clock[0]+=timedelta(seconds=step['wait']);return {'command':None,'not_before':clock[0].isoformat()}
    command={'job_id':current['id'],'lease_id':'b'*32,'step':current['index'],'issued_at':clock[0].isoformat(),'expires_at':(clock[0]+timedelta(seconds=5)).isoformat(),**step};current['command']=command;return {'command':command}
   if args['stage']=='confirm':return {'confirmed':True,'command':current['command']}
   current['index']+=1;done=current['index']==len(current['steps'])
   if done:queue.pop(0)
   return {'delivered':done}
  async def call(service,data):
   calls.append((service,data))
   if service=='media_player.volume_set' and isinstance(data['entity_id'],list):values[policy['mode']]='Dormindo'
  async def auth(iid,args,rid,result):return {'schema':'cp.local.effect627.v1','authorization_mode':'offline_vendor_signed_entitlement','decision':'allow','entitlement_type':'paid','installation_id':iid,'sku':'CP-MAINTENANCE','operation':module.OP,'issued_at':clock[0].isoformat(),'expires_at':(clock[0]+timedelta(seconds=5)).isoformat()}
  relay=module.NotificationRelay('installation123',Path(d)/'ledger.db',execute=execute,call_service=call,approved_services=cfg['services'],approved_targets=cfg['targets'],volume_entities=cfg['volume_entities'],read_volume=lambda e:.4,clock=lambda:clock[0],monotonic=lambda:clock[0].timestamp());relay.local_confirmation=auth;relay.availability_guard=guard
  for _ in range(15):
   await relay.poll_once()
   if not queue:break
  assert not queue
  voices=[data for service,data in calls if service=='notify.alexa_media'];assert len(voices)==1;assert voices[0]['target']==settings['alexa_targets']
  volumes=[data for service,data in calls if service=='media_player.volume_set'];assert len(volumes)==3;assert all(x['volume_level']==.4 for x in volumes[1:])
  assert sum(service=='notify.mobile_app_fixture_phone' for service,data in calls)==2
asyncio.run(relay_test())
print('PASS: exact iPhone + 2 selected Echos; no other targets; Dormindo/Visita/normal silence/holiday/manual holiday/nonworkday/unknown house modes suppress Alexa only; boundary times; planner contract sends phone only when quiet; in-progress volume restores, next job rechecks silence')
# Admin changes update only a previously delegated, identity-bound local approval.
loaded=[{'schema':1,'approved':True,'installation_id':'installation123','entry_id':'entry123','allow_ui_destination_updates':False,'silence_guard':policy,'permissions':{'enabled':True,'services':['script.notificar_alexa_ou_celular'],'targets':[],'volume_entities':[]}}];fail_save=[False];saved=[];created=[]
class Store:
 def __init__(self,*a,**kw):pass
 async def async_load(self):return loaded[0]
 async def async_save(self,value):
  if fail_save[0]:raise OSError('store unavailable')
  saved.append(value);loaded[0]=value
storage=types.ModuleType('homeassistant.helpers.storage');storage.Store=Store;sys.modules['homeassistant']=types.ModuleType('homeassistant');sys.modules['homeassistant.helpers']=types.ModuleType('homeassistant.helpers');sys.modules['homeassistant.helpers.storage']=storage
class Relay:
 def __init__(self):self.closed=False;self.local_confirmation=object()
 def close(self):self.closed=True
async def make(*args):
 relay=Relay();created.append(relay);return relay
ns['make_relay']=make
async def owner_test():
 old=Relay();adapter=ns['NotificationAdapter'](hass,None,None,old);adapter.entry=types.SimpleNamespace(entry_id='entry123');adapter.iid='installation123';adapter.client=None;adapter.folder=r;adapter._unsub=lambda:None
 await adapter.configure_from_owner(settings);assert adapter.relay is old and not created
 loaded[0]['allow_ui_destination_updates']=True;await adapter.configure_from_owner(settings)
 assert old.closed and adapter.relay is created[-1] and adapter.relay.local_confirmation is old.local_confirmation
 assert set(saved[-1]['permissions']['services'])==available and saved[-1]['permissions']['targets']==settings['alexa_targets'];assert saved[-1]['silence_guard']==policy
 current=adapter.relay;fail_save[0]=True
 try:await adapter.configure_from_owner(settings);raise AssertionError('save failure ignored')
 except OSError:pass
 assert adapter.relay is current and not current.closed and created[-1].closed
asyncio.run(owner_test());print('PASS: no implicit activation; owner delegation required; live selected-policy update retains native proof; preserves guards; atomic store failure retains old relay and closes unused replacement')
# Only a successful admin settings write can update the local destination grant.
controller_tree=ast.parse((r/'adapters/maintenance/runtime.py').read_text(encoding='utf-8'))
controller_env={'asyncio':asyncio,'notifications':types.SimpleNamespace(PREFIX='cloudpelizzon/maintenance/notifications/')}
controller_class=next(x for x in controller_tree.body if isinstance(x,ast.ClassDef) and x.name=='Controller');exec(compile(ast.Module(body=[controller_class],type_ignores=[]),'controller','exec'),controller_env)
async def controller_test():
 changes=[];allowed=[True]
 class Bridge:
  async def handle(self,*args,**kw):return {'allowed':allowed[0]}
 class Notifications:
  lock=asyncio.Lock();relay=None
  async def remote(self,*args):return {'settings':settings}
  async def configure_from_owner(self,value,**kwargs):changes.append(value)
 obj=controller_env['Controller'].__new__(controller_env['Controller']);obj.closed=False;obj.notifications=Notifications();obj.bridge=Bridge()
 async def record():pass
 obj.record=record
 for admin,decision in [(False,True),(True,False)]:
  allowed[0]=decision;await obj.handle('cloudpelizzon/maintenance/settings/update',{'notifications':settings},admin=admin)
 assert not changes
 allowed[0]=True;await obj.handle('cloudpelizzon/maintenance/settings/update',{'notifications':settings},admin=True);assert changes==[settings]
asyncio.run(controller_test());print('PASS: non-admin or denied write cannot update local destination approval; successful admin write can')
