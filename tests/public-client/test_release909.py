"""Composed OAuth and bootstrap contracts; no account, network or device actions."""
import ast,asyncio,sys,types,unittest,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'custom_components/cloudpelizzon'
class NotReady(Exception):pass
class Cases(unittest.IsolatedAsyncioTestCase):
 def setUp(self):
  self.calls=[];self.parent=types.SimpleNamespace(entry_id='fixture-backup',domain='cloudpelizzon',data={'_cloudpelizzon_module804':'backup'})
  self.entry=types.SimpleNamespace(data={'kind':'google_drive_oauth','parent_entry_id':'fixture-backup'})
  async def executor(fn,*a):return fn(*a)
  self.hass=types.SimpleNamespace(data={'cloudpelizzon_backup':{'entry':self.parent}},async_add_executor_job=executor)
  def verify(sku):self.calls.append(('verify',sku));return {}
  def load(h):return types.SimpleNamespace(guard=types.SimpleNamespace(verify=verify),close=lambda:self.calls.append(('close',)))
  async def setup(h,e,d):self.calls.append(('oauth',d))
  async def unload(h,e,d):self.calls.append(('unload',d));return True
  runtime=types.ModuleType('cp_backup147.connections.runtime');runtime.setup_oauth_entry=setup;runtime.unload_oauth_entry=unload
  self.old={k:sys.modules.get(k) for k in ['cp_backup147','cp_backup147.connections','cp_backup147.connections.runtime','homeassistant.exceptions']}
  sys.modules['cp_backup147']=types.ModuleType('cp_backup147');sys.modules['cp_backup147.connections']=types.ModuleType('cp_backup147.connections');sys.modules[runtime.__name__]=runtime
  exc=types.ModuleType('homeassistant.exceptions');exc.ConfigEntryNotReady=NotReady;sys.modules[exc.__name__]=exc
  tree=ast.parse((C/'backup_oauth_entry859.py').read_text(encoding='utf-8'));self.scope={'load_module':load,'DOMAIN':'cloudpelizzon_backup'}
  exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,(ast.AsyncFunctionDef,ast.FunctionDef))],type_ignores=[]),'oauth-entry','exec'),self.scope)
 def tearDown(self):
  for k,v in self.old.items():
   if v is None:sys.modules.pop(k,None)
   else:sys.modules[k]=v
 async def test_existing_parent_only(self):
  self.assertTrue(await self.scope['async_setup_entry'](self.hass,self.entry));self.assertEqual(self.calls,[('verify','CP-BACKUP'),('close',),('oauth','cloudpelizzon_backup')])
 async def test_no_parent_waits(self):
  self.hass.data={}
  with self.assertRaises(NotReady):await self.scope['async_setup_entry'](self.hass,self.entry)
  self.assertEqual(self.calls,[])
 async def test_wrong_parent_refused(self):self.entry.data['parent_entry_id']='other';self.assertFalse(await self.scope['async_setup_entry'](self.hass,self.entry));self.assertEqual(self.calls,[])
 async def test_new_engine_import_refused(self):self.entry.data={};self.assertFalse(await self.scope['async_setup_entry'](self.hass,self.entry));self.assertEqual(self.calls,[])
 async def test_denied_license_no_oauth(self):
  def deny(h):return types.SimpleNamespace(guard=types.SimpleNamespace(verify=lambda sku:(_ for _ in ()).throw(PermissionError('denied'))),close=lambda:self.calls.append(('close',)))
  self.scope['load_module']=deny
  with self.assertRaises(PermissionError):await self.scope['async_setup_entry'](self.hass,self.entry)
  self.assertEqual(self.calls,[('close',)])
 async def test_unload_only_oauth(self):await self.scope['async_unload_entry'](self.hass,self.entry);self.assertEqual(self.calls,[('unload','cloudpelizzon_backup')])
 async def test_parent_contract(self):
  tree=ast.parse((C/'public_backup147/component/config_flow.py').read_text(encoding='utf-8'));cls=next(x for x in tree.body if isinstance(x,ast.ClassDef));fn=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name=='_parent');env={'DOMAIN':'cloudpelizzon_backup','GOOGLE_KIND':'google_drive_oauth'};exec(compile(ast.Module(body=[fn],type_ignores=[]),'parent','exec'),env)
  obj=types.SimpleNamespace(hass=self.hass);self.assertIs(env['_parent'](obj),self.parent)
  for domain,data in [('cloudpelizzon',{}),('cloudpelizzon',{'_cloudpelizzon_module804':'lighting'}),('other',{}),('cloudpelizzon_backup',{'kind':'google_drive_oauth'})]:
   self.hass.data['cloudpelizzon_backup']['entry']=types.SimpleNamespace(domain=domain,data=data);self.assertIsNone(env['_parent'](obj))
 async def test_managed_component_preservation(self):
  tree=ast.parse((C/'backup_installer147.py').read_text(encoding='utf-8'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='prepare_component')
  env={'Path':Path,'__file__':str(C/'backup_installer147.py'),'safe':lambda p:p,'write':lambda p,b:p.write_bytes(b)};exec(compile(ast.Module(body=[fn],type_ignores=[]),'prepare','exec'),env)
  with tempfile.TemporaryDirectory() as td:
   target=Path(td)/'custom_components/cloudpelizzon_backup';target.mkdir(parents=True);canary=target/'owned.txt';canary.write_text('preserve')
   with self.assertRaises(PermissionError):env['prepare_component'](td)
   self.assertEqual(canary.read_text(),'preserve')
 async def test_scopes_readonly_and_hooks_present(self):
  t=(C/'public_backup147/component/config_flow.py').read_text(encoding='utf-8');self.assertIn('https://www.googleapis.com/auth/drive.readonly',t);self.assertNotIn("'https://www.googleapis.com/auth/drive'",t)
  text=(C/'public_backup147/component/__init__.py').read_text(encoding='utf-8');self.assertIn('await async_setup_recovery(hass,entry,namespace.guard.verify)',text);self.assertIn('await async_setup_drive_validation(hass,entry,namespace.guard.verify)',text)
if __name__=='__main__':unittest.main()
