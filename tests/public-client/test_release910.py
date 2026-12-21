"""Functional signed-package/version interoperability; no credentials or network."""
from pathlib import Path
import ast,json,base64,hashlib,unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
ROOT=Path(__file__).resolve().parents[2];C=ROOT/'custom_components/cloudpelizzon'
class Cases(unittest.TestCase):
 def scope(self):
  release=ast.literal_eval(next(n.value for n in ast.parse((C/'alexa_release53.py').read_text()).body if isinstance(n,ast.Assign)))
  tree=ast.parse((C/'alexa_distribution53.py').read_text());nodes=[n for n in tree.body if getattr(n,'name',None) in {'canonical','verify_packet'}]
  ns={'json':json,'base64':base64,'hashlib':hashlib,'Ed25519PublicKey':Ed25519PublicKey,'RELEASE':release,'SKU':'CP-ALEXA','PREFIX':b'CP-NATIVE-PACKAGE627-V1\n'};exec(compile(ast.Module(body=nodes,type_ignores=[]),'public-package','exec'),ns);return ns
 def test_official_manifest_binds_exact_version_and_binary(self):
  ns=self.scope();packet=json.loads((Path(__file__).parent/'fixtures/alexa054-manifest.json').read_text());m,name=ns['verify_packet'](packet)
  self.assertEqual(m['release'],'0.5.4');self.assertEqual(name,'cp_alexa53.cpython-314-x86_64-linux-musl.so');self.assertIn('cp_alexa53.commands54',m['modules'])
 def test_existing_trust_key_preserved(self):self.assertEqual(self.scope()['RELEASE']['public_key'],'335e4e4795fc6abeb24e088e701f2939280f9f9736d92ed1d5580aef99d9215e')
 def test_delivery_route_and_readme_match_candidate(self):
  text=(C/'alexa_distribution53.py').read_text();self.assertIn('route=package54',text);self.assertIn("'version':RELEASE['version']",text);self.assertIn('download_alexa54',text);self.assertNotIn("m['release']!='0.5.3'",text)
  self.assertEqual(json.loads((C/'manifest.json').read_text())['version'],'9.0.10');readme=(ROOT/'README.md').read_text();self.assertIn('Adicionar por link',readme);self.assertIn('Dispositivos e serviços',readme);self.assertNotIn('estável **7.0.2**',readme)
if __name__=='__main__':unittest.main()
