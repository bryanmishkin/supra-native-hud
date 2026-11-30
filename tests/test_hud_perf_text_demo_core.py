"""Exercise the host adapter against the unchanged production HUD core."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DemoCoreTest(unittest.TestCase):
    def test_performance_transitions_and_invalid_input_withdrawal(self):
        with tempfile.TemporaryDirectory() as temporary:
            executable = Path(temporary) / 'demo-core'
            subprocess.run([
                'c++', '-std=c++11', '-Wall', '-Wextra', '-Werror',
                str(ROOT / 'tools/hud_perf_text_demo_core.cpp'),
                str(ROOT / 'src/hud_core.cpp'), '-o', str(executable),
            ], check=True)
            values = subprocess.run([str(executable)], input=(
                '1000 4250 170 100 1 1 0\n'
                '2000 6200 210 100 1 1 0\n'
                '3000 6500 210 100 1 1 0\n'
                '4000 4000 170 100 1 0 0\n'
                '5000 4000 170 100 0 1 0\n'
                '6000 1000 100 100 1 1 0\n'
                '7000 1000 100 100 1 1 1\n'
            ), text=True, capture_output=True, check=True)
        rows = [json.loads(line) for line in values.stdout.splitlines()]
        self.assertEqual([row['shift_lights'] for row in rows[:3]], [0, 4, 5])
        self.assertAlmostEqual(rows[0]['boost_psi'], 10.15, places=2)
        self.assertTrue(rows[3]['visible'])
        self.assertFalse(rows[3]['boost_visible'])
        self.assertEqual(rows[4]['action'], 2)  # ClearOwned after invalid RPM
        self.assertFalse(rows[4]['visible'])
        self.assertTrue(rows[5]['visible'])  # Fresh valid data recovers
        self.assertEqual(rows[6]['action'], 2)  # Factory overlay withdraws
        self.assertFalse(rows[6]['visible'])


if __name__ == '__main__':
    unittest.main()
