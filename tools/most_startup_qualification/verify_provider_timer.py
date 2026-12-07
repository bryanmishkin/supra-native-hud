"""Execute the exact installed starter's provider registration and timer paths.

Synthetic process/interface records; native function entries and list traversal.
The OS process-creation wrapper returns a disclosed success/failure. No target
process is launched. No availability flag or timer-list insertion is substituted.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'v3_most_20261203'))
from verify_starter_dependencies import Native, REG, SHA
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC, UC_ARM_REG_LR


class Provider(Native):
    def __init__(self, path, spawn_result):
        super().__init__(path)
        self.spawn_result = spawn_result
        self.consumer = None
        self.native_imports = set()
        # A real C environment is a terminated pointer array, never NULL.
        self.word(self.word(0x106c08), self.alloc(4))

    def cstr(self, p):
        result = bytearray()
        for _ in range(4096):
            c = bytes(self.u.mem_read(p, 1))
            if c == b'\0':
                return bytes(result)
            result.extend(c)
            p += 1
        raise AssertionError('unterminated fixture string')

    def returned(self, value):
        self.u.reg_write(UC_ARM_REG_R0, value & 0xffffffff)
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))

    def hook(self, u, pc, size, data):
        self.visited.add(pc)
        a = [u.reg_read(r) for r in REG]
        if pc == 0x113aac:
            if a[0] == self.consumer:
                self.calls.append({'boundary': 'inert factory launch', 'process': a[0]})
                self.returned(1)
            # Execute the entire original provider launch function.
            return
        if pc == 0x10d70c:
            self.calls.append({'boundary': 'modeled OS process-creation wrapper',
                               'result': self.spawn_result,
                               'executable': self.cstr(a[0]).decode()})
            self.returned(self.spawn_result)
            return
        if pc == 0x10574c:
            self.calls.append({'boundary': 'inert ordinary log', 'level': a[0],
                               'format': self.cstr(a[1]).decode()})
            self.returned(0)
            return
        name = self.imports.get(pc)
        if name:
            self.native_imports.add(name)
        if name in ('stat', 'procmgr_event_notify', 'getpid'):
            self.returned(-1 if name == 'stat' else 0)
            return
        if name == 'SignalKill':
            self.calls.append({'boundary': 'modeled event-loop wakeup', 'arguments': a})
            self.returned(0)
            return
        if name == 'snprintf':
            fmt = self.cstr(a[2])
            assert fmt == b'LD_PRELOAD_%s', fmt
            value = fmt.replace(b'%s', self.cstr(a[3]))
            assert a[1] > 0
            u.mem_write(a[0], value[:a[1]-1] + b'\0')
            self.returned(len(value))
            return
        if name in ('strlen', 'strdup', 'getenv', 'strcmp', 'strchr', 'strrchr'):
            if name == 'strlen':
                value = len(self.cstr(a[0]))
            elif name == 'strdup':
                raw = self.cstr(a[0]) + b'\0'
                value = self.alloc(len(raw))
                u.mem_write(value, raw)
            elif name == 'getenv':
                value = 0
            elif name == 'strcmp':
                left, right = self.cstr(a[0]), self.cstr(a[1])
                value = (left > right) - (left < right)
            else:
                raw = self.cstr(a[0]) + b'\0'
                needle = bytes([a[1]])
                index = raw.find(needle) if name == 'strchr' else raw.rfind(needle)
                value = a[0]+index if index >= 0 else 0
            self.returned(value)
            return
        super().hook(u, pc, size, data)

    def registered(self, interface):
        return bool(self.call(0x1089c4, self.word(0x10382c), interface))

    def advance(self, when):
        self.now = when
        self.call(0x1134ac, 1)
        # Walk the actual native monitor list, not the interface in isolation.
        self.call(0x1158b8, -6)


def scenario(path, outcome):
    n = Provider(path, -1 if outcome == 'load_failure' else 4242)
    # Two contiguous process records for original native configuration iteration.
    processes = n.alloc(2*0xb8)
    original = bytes(n.u.mem_read(n.proc, 0xb8))
    n.u.mem_write(processes, original)
    n.u.mem_write(processes+0xb8, original)
    n.proc, n.consumer = processes, processes+0xb8
    cfg = n.word(0x103844)
    n.word(cfg+0x40, processes)
    n.word(cfg+0x44, 2)
    ready = n.ifaces[-1]
    n.word(ready+4, 71)
    n.word(ready+8, 0)
    n.word(ready+0xc, 0)  # constructor IDLE, not a pre-armed desired state
    n.word(ready+0x18, 0)
    n.word(ready+0x10, n.string('/proc/mount/dev/name/local/supra-v3-capture-ready'))
    n.word(n.proc+4, 124)
    n.word(n.proc+0x24, n.string('/opt/hmi/bin/supra-v3-early-recorder-qnx'))
    n.array(0x5c, [n.ifaces[1]])
    n.array(0x64, [])
    n.array(0x74, [ready])
    oldproc = n.proc
    n.proc = n.consumer
    n.array(0x64, [ready])
    n.word(n.consumer+4, 105)
    n.proc = oldproc
    assert not n.registered(ready)
    assert n.call(0x1165e8, n.consumer) == 0
    n.call(0x11745c, n.proc, 4)
    provider_state_after_launch = n.word(n.proc+8)
    registered_after_launch = n.registered(ready)
    assert registered_after_launch == (outcome != 'load_failure')
    n.call(0x1134ac, 1)
    if outcome == 'ready':
        n.stat_result = 0
        n.call(0x1158b8, -1)
    elif outcome == 'exit_before_ready':
        # Execute the same provider-status operation invoked by native child
        # termination at 0x115a00, rather than writing desired state ourselves.
        n.call(0x11397c, n.proc, 3)
        n.call(0x1158b8, -1)
    n.advance(1.6)
    at_600ms = {'state': n.word(ready+8), 'remaining_ms': n.word(ready+0x28),
                'admitted': n.call(0x1165e8, n.consumer)}
    n.advance(6.0)
    after = {'state': n.word(ready+8), 'desired': n.word(ready+0xc),
             'remaining_ms': n.word(ready+0x28), 'registered': n.registered(ready),
             'admitted': n.call(0x1165e8, n.consumer)}
    expected = outcome in ('ready', 'alive_without_readiness')
    assert bool(after['admitted']) == expected, (outcome, after)
    if outcome == 'load_failure':
        assert after['remaining_ms'] == 500 and not after['registered']
    post_start_exit = None
    if expected:
        assert n.word(n.consumer+8) == 3
        launches_before = sum(c['boundary'] == 'inert factory launch' for c in n.calls)
        n.call(0x11397c, n.proc, 3)
        n.call(0x1158b8, -1)
        launches_after = sum(c['boundary'] == 'inert factory launch' for c in n.calls)
        assert n.word(n.consumer+8) == 3 and launches_before == launches_after
        post_start_exit = {'consumer_state': 3, 'extra_launches': 0}
    return {'case': outcome, 'provider_state_after_launch': provider_state_after_launch,
            'registered_after_launch': registered_after_launch,
            'after_600ms': at_600ms, 'after_5000ms': after,
            'provider_exit_after_consumer_launch': post_start_exit,
            'visited_provider_registration': 0x11657c in n.visited,
            'calls': n.calls, 'modeled_imports': sorted(n.native_imports)}


def run(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    cases = [scenario(path, c) for c in ('load_failure', 'exit_before_ready',
                                        'alive_without_readiness', 'ready')]
    return {'starter_sha256': SHA, 'cases': cases,
            'decision': 'REJECT current provider-owned timed-readiness startup draft',
            'reason': 'Missing provider process does not arm its interface monitor; early provider exit also does not release the consumer through this timed dependency.',
            'scope': 'Original ARM function entries, dependency lists, timer arithmetic, monitor traversal and notifications. Synthetic records and clock/stat results. OS process creation and ordinary logging are disclosed boundaries. No QNX ARM boot or vehicle execution.',
            'passed': True}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--starter', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    result = run(a.starter)
    with a.out.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(result['decision'])
