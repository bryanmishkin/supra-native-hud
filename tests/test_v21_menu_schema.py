import json,sys,tempfile,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from generate_v21_metric_menu import generate,METRICS,COLORS
class Menu(unittest.TestCase):
 def test_generation_and_references(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'new';root=generate(path)
   self.assertEqual((path/'SupraV22Settings.xml').read_bytes(),(Path(__file__).resolve().parents[1]/'settings/SupraV24Settings/SupraV22Settings.xml').read_bytes())
   for table in ('actions','models','hmiStates'):
    ids=[e.get('id') for e in root.find('.//'+table)];self.assertEqual(len(ids),len(set(ids)))
   # Native HMI action/model identifiers must not collide across tables.
   # State event identifiers are a separate namespace (existing state24 and
   # action24 coexist); checking only uniqueness within each table missed212.
   ids=[e.get('id') for table in ('actions','models') for e in root.find('.//'+table)]
   self.assertEqual(len(ids),len(set(ids)))
   for slot in range(5):self.assertEqual([x.get('text') for x in root.findall(f".//hmiState[@id='{20+slot}']/components/checkbox")],METRICS)
   self.assertEqual([x.get('text') for x in root.findall(".//hmiState[@id='12']/components/checkbox")],['Wave','Converge','Orbit','Ramp'])
   self.assertEqual([x.get('text') for x in root.findall(".//hmiState[@id='13']/components/checkbox")],COLORS)
   self.assertEqual(len(root.find(".//hmiState[@id='10']/components")),8)
   self.assertEqual(len(root.find(".//hmiState[@id='15']/components")),3)
   for band in range(3):self.assertEqual([x.get('text') for x in root.findall(f".//hmiState[@id='{30+band}']/components/checkbox")],COLORS)
   textids=set(json.loads((path/'texts.json').read_text()))
   for node in root.findall('.//textIdModel'):self.assertIn(node.get('textId'),textids)
   with self.assertRaises(FileExistsError):generate(path)
if __name__=='__main__':unittest.main()
