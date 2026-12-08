import json,unittest
from test_v222_upgrade import V222Tests
from v2_upgrade import Upgrade
class V23Tests(V222Tests):
 def setUp(self):
  super().setUp();self.m.update(format='supra-v23-upgrade-1',candidate_version='2.3');(self.kit/'manifest.json').write_text(json.dumps(self.m));self.u=Upgrade(self.b,self.kit)
if __name__=='__main__':unittest.main()
