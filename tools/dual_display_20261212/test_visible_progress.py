#!/usr/bin/env python3
import json
from pathlib import Path
import tempfile
import unittest
from visible_progress import VisibleProgress


class ProgressTests(unittest.TestCase):
    def test_alternating_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'events';p=VisibleProgress(path)
            for i in range(1000):
                p.observe(i/10, bytes([int((i/10)%1 >= .5)]), i)
            rows=[json.loads(x) for x in path.read_text().splitlines()]
            self.assertGreater(len(rows),300)
            self.assertLess(max(x['unchanged_seconds'] for x in rows),1)

    def test_old_pixels_despite_new_source(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'events';p=VisibleProgress(path)
            with self.assertRaisesRegex(AssertionError,'Frozen'):
                for i in range(70):p.observe(i/10,b'old frame',i)
            self.assertGreater(json.loads(path.read_text().splitlines()[-1])['unchanged_seconds'],5)

    def test_refuse_existing_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'events';path.write_text('original')
            with self.assertRaises(FileExistsError):VisibleProgress(path).observe(0,b'frame',0)
            self.assertEqual(path.read_text(),'original')


if __name__=='__main__':unittest.main()
