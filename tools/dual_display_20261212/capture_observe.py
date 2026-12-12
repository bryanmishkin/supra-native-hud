#!/usr/bin/env python3
"""Observe stock capture start/stop returns in one owned, disposable emulator.

Uses QEMU hardware breakpoints only: no guest memory/register writes, injected
calls, changed return values or receiver patches. Stops perturb scheduling; this
is diagnostic evidence, not the unobserved performance/acceptance run.
"""
import argparse, hashlib, json, os, socket, struct, subprocess, sys, time
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--workspace', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--seconds', type=int, default=900)
p.add_argument('--minimal', action='store_true', help='Original five start/stop observation points')
p.add_argument('--trace-plugin', type=Path, help='Additional observation-only host plugin')
p.add_argument('--activity-proof', type=Path, help='Prior native trace identifying activity; validate stable header before reads')
p.add_argument('--qemu', type=Path, help='Explicit isolated peripheral-model executable; recorded by hash')
a = p.parse_args()
root = a.workspace.resolve()
out = a.output.resolve()
out.mkdir(parents=True, exist_ok=False)
repo = Path(__file__).resolve().parents[2]
real = root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3/build-x86/qemu-system-arm'
if a.qemu: real=a.qemu.resolve()
source = root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin'
code = source.read_bytes()
assert hashlib.sha256(code).hexdigest() == '4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
port_socket = socket.socket()
port_socket.bind(('127.0.0.1', 0))
port = port_socket.getsockname()[1]
port_socket.close()
wrapper = out/'qemu-observation-launch'
wrapper.write_text('#!'+sys.executable+'\nimport os,sys,json\na=sys.argv[1:]\n'
    +'if "minidig" in a:a += ["-gdb", "tcp:127.0.0.1:'+str(port)+'", "-S"]\n'
    +('if "minidig" in a:a += ["-plugin", '+repr(str(a.trace_plugin.resolve())+',out='+str(out/'plugin-events.jsonl'))+']\n' if a.trace_plugin else '')
    +'with open('+repr(str(out/'launches.jsonl'))+', "a") as f:f.write(json.dumps(a)+"\\n")\n'
    +'os.execv('+repr(str(real))+', ['+repr(str(real))+']+a)\n')
wrapper.chmod(0o700)
(out/'observation-identity.json').write_text(json.dumps(dict(
    source_sha256=hashlib.sha256(code).hexdigest(),
    qemu_sha256=hashlib.sha256(real.read_bytes()).hexdigest(),
    observer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    scope=__doc__, port=port), indent=2)+'\n')
(out/Path(__file__).name).write_bytes(Path(__file__).read_bytes())
if a.trace_plugin:
    (out/'plugin-identity.json').write_text(json.dumps(dict(path=str(a.trace_plugin.resolve()),sha256=hashlib.sha256(a.trace_plugin.read_bytes()).hexdigest())))
command = [sys.executable, str(repo/'tools/cluster_hud_coexistence_008/boot.py'),
    '--prepared', str(root/'outputs/hud-full-emulator-008/supra-mid'),
    '--hmiemu', str(root/'work/hmiemu-reference'), '--qemu', str(wrapper),
    '--lab', str(out/'boot'), '--seconds', str(a.seconds)]
sys.path.insert(0, str(root/'work/hmiemu-reference'))
from hmiemu.run.qgdb import G as BaseG
class G(BaseG):
    def cmd(self, command):
        # Enforce observation-only commands at the command boundary as well.
        assert command[:1] not in ('M', 'X', 'P', 'G'), command
        self.send(command)
        reply = self.recv(5)
        if reply is None: raise TimeoutError(command)
        return reply

def words(g, address, size=64):
    raw = g.mem(address, size)
    if len(raw) != size: raise RuntimeError('Unreadable native object '+hex(address))
    return list(struct.unpack('<%dI'%(size//4), raw))

labels = {0x18c738:'capture-start-enter', 0x18c74c:'port-start-return',
          0x10e8f2:'capture-start-return', 0x18c76a:'capture-stop-enter',
          0x10ec9c:'capture-stop-return',
          0x10c816:'port-async-enter', 0x10c81a:'port-async-return',
          0x10c16e:'stop-reset-enter', 0x10c172:'stop-reset-return',
          0x10c17e:'stop-drain-enter', 0x10c182:'stop-drain-return'}
if a.minimal:
    labels={k:v for k,v in labels.items() if k in (0x18c738,0x18c74c,0x10e8f2,0x18c76a,0x10ec9c)}
started = time.monotonic()
g = None
events = []
errors = []
handle = None
activity_proof = None
if a.activity_proof:
    proof_rows = [json.loads(x) for x in a.activity_proof.read_text().splitlines()]
    activity_proof = next(x for x in proof_rows if x['kind']=='kernel-async-enter')
    (out/'activity-proof.json').write_text(json.dumps(dict(path=str(a.activity_proof.resolve()),
        sha256=hashlib.sha256(a.activity_proof.read_bytes()).hexdigest(), row=activity_proof),indent=2)+'\n')
with (out/'runner.stdout').open('w') as stdout, (out/'runner.stderr').open('w') as stderr, (out/'capture-events.jsonl').open('w') as log:
    child = subprocess.Popen(command, stdout=stdout, stderr=stderr)
    (out/'owned-runner.json').write_text(json.dumps(dict(pid=child.pid, argv=command)))
    try:
        until = time.monotonic()+30
        while time.monotonic()<until:
            try: g=G(port);break
            except OSError: time.sleep(.1)
        if g is None: raise RuntimeError('No owned QEMU observation port')
        for address in labels:
            assert g.cmd('Z1,%x,2'%address)==b'OK'
        g.send('c')
        while child.poll() is None and time.monotonic()-started<a.seconds+10:
            if (out/'stop-request').exists(): break
            reply=g.recv(.25)
            if reply is None: continue
            regs=g.regs();pc=regs[15]&~1
            if pc not in labels: raise RuntimeError('Unexpected stop '+hex(pc))
            # Ignore any unrelated address space; never assume a literal PC match.
            expected=code[pc-0x10000:pc-0x10000+4]
            if g.mem(pc,4)==expected:
                row=dict(kind=labels[pc], host_ns=time.monotonic_ns(), pc=hex(pc),
                         regs=regs, result=regs[0])
                if pc in (0x18c738,0x18c76a): handle=regs[0]
                if handle:
                    obj=words(g,handle)
                    row.update(handle=hex(handle), object_words=obj)
                    row['capture_state_hex']=g.mem(0xd38b10,64).hex()
                    row['driver_table']=words(g,obj[0],0x30) if obj[0] else []
                    row['port_object']=words(g,obj[1],0x30)
                    if not a.minimal:
                        state=row['port_object'][2]
                        row['port_state_address']=hex(state)
                        row['port_state_words']=words(g,state,0xc4)
                    table=row['port_object'][0]
                    row['port_table']=words(g,table,0x48) if table else []
                    if activity_proof:
                        aw=words(g,activity_proof['activity'],0x40)
                        # Header type, callback context and owning task must match
                        # the prior native resolution. Never substitute a pointer
                        # into the receiver or treat an unmatched address as proof.
                        assert [aw[i] for i in (0,2,3,4)] == [activity_proof['activity_words'][i] for i in (0,2,3,4)]
                        row['activity_address']=activity_proof['activity']
                        row['activity_words']=aw
                events.append(row);log.write(json.dumps(row)+'\n');log.flush()
                print(row['kind'], 'return='+str(regs[0]) if pc in (0x18c74c,0x10e8f2,0x10ec9c) else '', flush=True)
            assert g.cmd('z1,%x,2'%pc)==b'OK'
            g.cmd('s')
            assert g.cmd('Z1,%x,2'%pc)==b'OK'
            g.send('c')
    except BaseException as exc:
        errors.append(type(exc).__name__+': '+str(exc))
        raise
    finally:
        # No factory/other emulator process is touched; the existing owned boot
        # runner performs its established bounded termination and input checks.
        if g is not None:
            try:
                g.stop()
                for address in labels: g.cmd('z1,%x,2'%address)
                g.cmd('D')
            except BaseException as exc: errors.append('detach: '+str(exc))
            g.k.close()
        (out/'boot/stop-request').touch()
        child.wait(timeout=25)
        (out/'result.json').write_text(json.dumps(dict(events=len(events),
            errors=errors, runner_returncode=child.returncode,
            original_image_unchanged=hashlib.sha256(source.read_bytes()).hexdigest()==hashlib.sha256(code).hexdigest(),
            scope=__doc__),indent=2)+'\n')
