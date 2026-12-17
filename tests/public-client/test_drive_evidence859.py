import copy
import sys
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'custom_components' / 'cloudpelizzon'))
from drive_evidence859 import plan
NOW = datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc)
SHA = 'a'*64

def fixture():
    target = dict(id='drive-copy', destination_id='drive', point_id='point', provider_copy_id='slug', stored_bytes=100,
                  availability='catalogued', native_current=True, revision=1, name='backup', integrity='not_verified')
    ref = dict(target, id='read-copy', destination_id='nas', read_verification=dict(method='sha256_full_read',
               provider_copy_id='slug', validated_bytes=100, sha256=SHA, validated_at=NOW.isoformat()))
    catalog = dict(destinations=[dict(id='drive', provider_kind='google_drive_addon', native_current=True)], copies=[target, ref])
    connection = dict(id='connection', provider='google_drive', enabled=True, selection={'folder_id':'folder-id'})
    files = [dict(id='file-id', size='100', sha256Checksum=SHA, parents=['folder-id'], mimeType='application/x-tar', trashed=False)]
    return catalog, connection, files

class EvidenceTests(unittest.TestCase):
    def run_plan(self, mutation=lambda c,n,f:None):
        c,n,f=fixture();mutation(c,n,f);return c,n,f,plan(c,n,f,NOW)
    def test_real_hash_and_size(self):
        c,n,f,r=self.run_plan();self.assertEqual(r['matched'],1);self.assertEqual(r['updates'][0]['kind'],'verified')
        p=r['updates'][0]['record']['copy_verification'];self.assertFalse(p['restoration_tested']);self.assertEqual(p['destination_evidence']['provider_file_id'],'file-id')
    def test_original_catalog_not_mutated(self):
        c,n,f=fixture();before=copy.deepcopy(c);plan(c,n,f,NOW);self.assertEqual(c,before)
    def test_idempotent(self):
        c,n,f,r=self.run_plan();c['copies'][0]=r['updates'][0]['record'];self.assertEqual(plan(c,n,f,NOW)['updates'],[])
    def test_no_reference(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'].pop())[3]['matched'],0)
    def test_old_reference(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1]['read_verification'].update(validated_at=(NOW-timedelta(days=8)).isoformat()))[3]['matched'],0)
    def test_future_reference(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1]['read_verification'].update(validated_at=(NOW+timedelta(days=1)).isoformat()))[3]['matched'],0)
    def test_unzoned_reference(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1]['read_verification'].update(validated_at='2026-12-15T17:00:00'))[3]['matched'],0)
    def test_wrong_point(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1].update(point_id='other'))[3]['matched'],0)
    def test_wrong_slug(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1]['read_verification'].update(provider_copy_id='other'))[3]['matched'],0)
    def test_same_destination_is_not_independent(self):
        self.assertEqual(self.run_plan(lambda c,n,f:c['copies'][1].update(destination_id='drive'))[3]['matched'],0)
    def test_conflicting_references(self):
        def change(c,n,f):
            r=copy.deepcopy(c['copies'][1]);r['id']='other-ref';r['destination_id']='pve';r['read_verification']['sha256']='b'*64;c['copies'].append(r)
        self.assertEqual(self.run_plan(change)[3]['matched'],0)
    def test_duplicate_remote_hash(self):
        self.assertEqual(self.run_plan(lambda c,n,f:f.append(dict(f[0],id='duplicate')))[3]['matched'],0)
    def test_wrong_remote_size(self):
        self.assertEqual(self.run_plan(lambda c,n,f:f[0].update(size='101'))[3]['matched'],0)
    def test_no_provider_hash(self):
        self.assertEqual(self.run_plan(lambda c,n,f:f[0].pop('sha256Checksum'))[3]['matched'],0)
    def test_wrong_folder(self):
        self.assertEqual(self.run_plan(lambda c,n,f:f[0].update(parents=['other']))[3]['matched'],0)
    def test_trashed(self):
        self.assertEqual(self.run_plan(lambda c,n,f:f[0].update(trashed=True))[3]['matched'],0)
    def test_disabled(self):
        c,n,f=fixture();n['enabled']=False
        with self.assertRaises(ValueError):plan(c,n,f,NOW)
    def test_multiple_destinations(self):
        c,n,f=fixture();c['destinations'].append(dict(c['destinations'][0],id='other'))
        with self.assertRaises(ValueError):plan(c,n,f,NOW)
    def test_cross_point_reuse_fails_closed(self):
        c,n,f=fixture();c['copies'].extend([dict(c['copies'][0],id='d2',point_id='p2'),dict(c['copies'][1],id='r2',point_id='p2')])
        with self.assertRaises(ValueError):plan(c,n,f,NOW)
    def test_real_remote_change_invalidates_previous_evidence(self):
        c,n,f,r=self.run_plan();c['copies'][0]=r['updates'][0]['record'];f[0]['sha256Checksum']='b'*64
        r=plan(c,n,f,NOW);self.assertEqual(r['updates'][0]['kind'],'invalidated');self.assertNotIn('copy_verification',r['updates'][0]['record'])
    def test_always_same_records_and_fields(self):
        c,n,f,r=self.run_plan();changed=r['updates'][0]['record'];self.assertEqual(changed['id'],c['copies'][0]['id'])
        for k in set(c['copies'][0])-{'integrity','verification_attempt','copy_verification'}:self.assertEqual(c['copies'][0][k],changed[k])
    def test_obsolete_proof_renews_metadata_only(self):
        c,n,f,r=self.run_plan();c['copies'][0]=r['updates'][0]['record'];c['copies'][0]['copy_verification']['validated_at']=(NOW-timedelta(days=2)).isoformat()
        self.assertEqual(len(plan(c,n,f,NOW)['updates']),1)

if __name__=='__main__':unittest.main(verbosity=2)
