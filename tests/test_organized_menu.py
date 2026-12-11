"""Native descriptor structure and reachability; not a native UX substitute."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from generate_minimal_menu import generate


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.output = Path(self.tmp.name) / 'menu'
        self.root = generate(self.output).find('pluginApp')
        self.states = {int(x.get('id')): x for x in self.root.find('hmiStates')}
        self.actions = {int(x.get('id')): x for x in self.root.find('actions')}

    def buttons(self, state):
        return [int(c.get('action')) for c in self.states[state].find('components')
                if c.tag in ('button', 'checkbox')]

    def test_short_root_and_owned_shift_page(self):
        self.assertEqual(self.root.get('applicationType'), 'VehicleInformation')
        self.assertEqual(self.buttons(10), [25, 100, 8050, 8000])
        self.assertEqual(self.buttons(50), [29, 24, 26])
        self.assertEqual([int(x.get('action')) for x in self.states[12].find('components')], list(range(110, 119)))

    def test_view_specific_scope(self):
        expected = {51: [102, 101, 103], 52: [101, 103],
                    53: [8001, 8002], 54: [8001, 8002, 101, 103],
                    55: [8001, 8003], 56: [8001, 8003, 8004, 8005, 8006, 8007],
                    57: [8001, 8002, 101, 103]}
        for state, actions in expected.items():
            self.assertEqual(self.buttons(state), actions)
        self.assertEqual(self.buttons(40), list(range(8060, 8067)))
        self.assertTrue(all(state < 64 for state in self.states))
        for i in range(7):
            self.assertEqual(int(self.actions[8060+i].get('target')), 51+i)
        texts = json.loads((self.output / 'texts.json').read_text())
        self.assertNotIn('Minimal view settings', texts.values())
        self.assertIn('All five minimal views.', texts.values())
        # Static scope notes must fit the native page's narrow text column.
        notes = [texts[str(int(x.get('textId')))] for x in self.root.find('models')
                 if x.tag == 'textIdModel' and (int(x.get('id')) in (10031, 10032, 10300)
                                               or 10200 <= int(x.get('id')) <= 10206)]
        self.assertTrue(all(len(text) <= 33 for text in notes))

    def test_all_controls_reachable_and_ids_unique(self):
        for parent in ('models', 'actions', 'hmiStates'):
            ids = [x.get('id') for x in self.root.find(parent)]
            self.assertEqual(len(ids), len(set(ids)), parent)
        components = self.root.findall('.//components/*')
        ids = [x.get('id') for x in components]
        self.assertEqual(len(ids), len(set(ids)))
        models = {x.get('id') for x in self.root.find('models')}
        reached, pending = set(), [10]
        while pending:
            state = pending.pop()
            if state in reached:
                continue
            reached.add(state)
            for c in self.states[state].find('components'):
                for key in ('model', 'textModel'):
                    if c.get(key):
                        self.assertIn(c.get(key), models)
                for key in ('action', 'changeAction'):
                    if c.get(key):
                        a = self.actions[int(c.get(key))]
                        if a.tag == 'hmiAction':
                            pending.append(int(a.get('target')))
        self.assertEqual(reached, set(self.states))


if __name__ == '__main__':
    unittest.main()
