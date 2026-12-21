"""Shared Alexa route: existing authentication, independent modules, no network."""
import ast,asyncio,io,json,types,unittest
from pathlib import Path
C=Path(__file__).resolve().parents[2]/'custom_components/cloudpelizzon'
class Bridge:
 closed=False
 def __init__(self):self.calls=0
 async def alexa(self,body):self.calls+=1;return {'version':'1.0','response':{'kind':'maintenance'}}
class View:
 def json(self,data,status_code=200):return types.SimpleNamespace(status_code=status_code,data=data)
class Request:
 def __init__(self,hass,raw=b'{"request":{}}',active=True):self.app={'hass':hass};self.content=types.SimpleNamespace(read=self.read);self.stream=io.BytesIO(raw);self.content_length=len(raw);self.user=types.SimpleNamespace(is_active=active) if active is not None else None
 def get(self,key):return self.user if key=='hass_user' else None
 async def read(self,n):return self.stream.read(n)
class Cases(unittest.IsolatedAsyncioTestCase):
 def setUp(self):
  tree=ast.parse((C/'adapters/maintenance/voice.py').read_text(encoding='utf-8'));names={'get_bridge','dispatch_alexa54','unique_object','invalid_constant','MaintenanceAlexaView'}
  nodes=[n for n in tree.body if getattr(n,'name',None) in names];self.ns={'asyncio':asyncio,'json':json,'KEY':'voice','KEY_HASS':'hass','URL':'/fixture','LIMIT':24000,'DENIED':'denied','VoiceBridge':Bridge,'HomeAssistantView':View};exec(compile(ast.Module(body=nodes,type_ignores=[]),'shared-route','exec'),self.ns);self.view=self.ns['MaintenanceAlexaView']();self.calls=[]
 async def test_alexa_without_maintenance(self):
  async def shared(body,legacy):self.calls.append('shared');return {'version':'1.0','response':{'kind':'audio'}}
  response=await self.view.post(Request(types.SimpleNamespace(data={'cloudpelizzon_shared_skill10':shared})));self.assertEqual(response.status_code,200);self.assertEqual(response.data['response']['kind'],'audio');self.assertEqual(self.calls,['shared'])
 async def test_maintenance_without_alexa(self):
  b=Bridge();r=await self.view.post(Request(types.SimpleNamespace(data={'voice':{'bridge':b}})));self.assertEqual(r.status_code,200);self.assertEqual(b.calls,1)
 async def test_unowned_audio_falls_back_once(self):
  b=Bridge()
  async def shared(body,legacy):self.calls.append('shared');return await legacy(body)
  r=await self.view.post(Request(types.SimpleNamespace(data={'voice':{'bridge':b},'cloudpelizzon_shared_skill10':shared})));self.assertEqual(r.status_code,200);self.assertEqual(b.calls,1);self.assertEqual(self.calls,['shared'])
 async def test_denied_audio_does_not_downgrade_to_maintenance(self):
  b=Bridge()
  async def shared(body,legacy):raise PermissionError('denied')
  r=await self.view.post(Request(types.SimpleNamespace(data={'voice':{'bridge':b},'cloudpelizzon_shared_skill10':shared})));self.assertEqual(r.status_code,503);self.assertEqual(b.calls,0)
 async def test_authentication_and_active_user_required(self):
  self.assertTrue(self.view.requires_auth)
  for active in [None,False]:self.assertEqual((await self.view.post(Request(types.SimpleNamespace(data={}),active=active))).status_code,401)
 async def test_missing_modules_fail_closed(self):self.assertEqual((await self.view.post(Request(types.SimpleNamespace(data={})))).status_code,503)
 async def test_malformed_duplicate_and_oversized_payloads(self):
  for raw in [b'bad',b'{"request":{},"request":{}}',b'x'*24001]:self.assertEqual((await self.view.post(Request(types.SimpleNamespace(data={}),raw=raw))).status_code,400)
 def test_official_host_capability_marker(self):self.assertTrue(self.view.supports_shared_audio54)
if __name__=='__main__':unittest.main()
