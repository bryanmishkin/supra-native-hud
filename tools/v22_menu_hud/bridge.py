"""Offline read-only native file observation -> isolated host preference mirror.

Only complete configured rounds (four baseline files, six for V2.3) are admitted. No UI
intent, expected setting, callback invocation or HUD drawing is used here.
The extra blank line proves the newline byte printed from each saved file.
"""
import hashlib
import json
import os
import re
import time

NAMES = ('dashboard-mode', 'shift-light-enabled', 'shift-mode', 'shift-rpm')
PREFIX = 'SUPRA_NATIVE_FILE /var/opt/supra-hud/v1/'


class Observer:
    def __init__(self, root, journal, choices=None):
        self.choices = choices or {}
        self.names = NAMES + tuple(self.choices)
        self.root, self.journal = root, journal
        self.round = None
        self.pending = None
        self.latest = None
        self.count = 0
        self.rejected = 0

    def line(self, line, offset):
        line = line.rstrip('\r\n')
        if self.pending:
            name, value = self.pending
            self.pending = None
            if line == '':
                self.add(name, (value + '\n').encode(), offset)
                return
            self.round = None
            self.rejected += 1
        if line.startswith('SUPRA_NATIVE_STATE '):
            if self.round is not None:
                self.rejected += 1
            self.round = {}
        elif line.startswith(PREFIX) and self.round is not None:
            match = re.fullmatch(re.escape(PREFIX) + r'([^ ]+) (.*)', line)
            if not match or match[1] not in self.names or match[1] in self.round:
                self.round = None
                self.rejected += 1
                return
            name, value = match.groups()
            valid = value == 'absent' or (value in self.choices[name] if name in self.choices else (value in ('on', 'off') if name in NAMES[:2]
                else value in ('steady', 'flash') if name == 'shift-mode'
                else bool(re.fullmatch(r'[1-7][0-9]00', value)) and 1000 <= int(value) <= 7000))
            if not valid:
                self.round = None
                self.rejected += 1
            elif value == 'absent':
                self.add(name, None, offset)
            else:
                self.pending = (name, value)

    def add(self, name, data, offset):
        self.round[name] = data
        if set(self.round) != set(self.names):
            return
        values = self.round
        self.round = None
        for name, data in values.items():
            path = self.root / name
            if data is None:
                if path.exists():
                    path.unlink()
            elif not path.exists() or path.read_bytes() != data:
                temporary = self.root / (name + '.bridge-new')
                with temporary.open('xb') as f:
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                temporary.replace(path)
        self.latest = values
        self.count += 1
        row = dict(round=self.count, serial_end_offset=offset,
                   host_monotonic_ns=time.monotonic_ns(),
                   files={k: None if v is None else dict(hex=v.hex(), sha256=hashlib.sha256(v).hexdigest())
                          for k, v in values.items()})
        self.journal.write(json.dumps(row) + '\n')
        self.journal.flush()
