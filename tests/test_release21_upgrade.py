"""Public release transaction preserves the existing exact rollback guards."""
import json,unittest
from unittest.mock import patch
import test_v24_upgrade as previous
from v2_upgrade import Upgrade,load,NAMES

class Tests(previous.Tests):
    def setUp(self):
        super().setUp()
        self.m.update(format='supra-public21-upgrade-1',candidate_version='2.4.1',public_candidate='2.1.0')
        p=patch('v2_upgrade.V241_WORKER',self.m['v2'][NAMES[1]]);p.start();self.addCleanup(p.stop)
        (self.kit/'manifest.json').write_text(json.dumps(self.m))
        self.u=Upgrade(self.b,self.kit);self.menu.u=self.u

    def test_rejects_old_candidate_even_with_consistent_local_hashes(self):
        from v2_upgrade import sha
        body=b'unreleased broken candidate'
        (self.kit/'v2'/NAMES[1]).write_bytes(body);self.m['v2'][NAMES[1]]=sha(body)
        (self.kit/'manifest.json').write_text(json.dumps(self.m))
        with self.assertRaises(ValueError):load(self.kit)

    def test_rejects_changed_supervisor(self):
        self.m['v2'][NAMES[0]]='0'*64
        (self.kit/'manifest.json').write_text(json.dumps(self.m))
        with self.assertRaises(ValueError):load(self.kit)

import test_v24_menu_upgrade as menus
import types
class CombinedMenuTests(menus.Tests):
    def test_combined_worker_menu_and_rollback_order_on_real_host_files(self):
        with patch.dict('sys.modules',{'test_v24_upgrade':types.SimpleNamespace(Tests=Tests)}):
            super().test_combined_worker_menu_and_rollback_order_on_real_host_files()

if __name__=='__main__':unittest.main()
