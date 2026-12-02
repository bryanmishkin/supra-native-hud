"""Two bounded failure/restart cycles in the local modified emulator only."""
import json, os, struct, time
from pathlib import Path
from PIL import Image
import numpy as np
from qmp_read import QMP
from heap_stats import heap_stats, snapshot_reader, PHYSICAL_BIAS
from expected import decode_frame, expected_frame

def exercise(ctx):
    out=ctx['out']; exchange=ctx['exchange']; shot=ctx['shot']
    patch=json.loads((Path(os.environ['AUTONATIVE_BUILD'])/'patches.json').read_text())
    assert patch['fault_at']==24
    q=QMP(ctx['qmp_path'],out/'qmp-commands.jsonl'); events=[]; cycles=[]; errors=[]
    def snapshot(label):
        data=q.read(PHYSICAL_BIAS+0x1000000,0x1000000,out/(label+'-heap.bin'))
        return data,heap_stats(snapshot_reader(data,0x1000000))
    data,before=snapshot('baseline')
    magic=struct.pack('<I',int(patch['state']['magic'],16)); offset=data.find(magic)
    assert offset>=0x30 and data.find(magic,offset+1)<0
    address=0x1000000+offset; size=patch['state']['bytes']; fields=patch['state']['fields']
    def state(label):
        raw=q.read(PHYSICAL_BIAS+address,size,out/(label+'-state.bin'))
        s=dict(zip(fields,struct.unpack('<'+'I'*(size//4),raw)))
        assert s['magic']==int(patch['state']['magic'],16) and s['widget']==address-0x30
        return s
    try:
        for cycle in range(2):
            prior_starts=state(f'fault-{cycle}-before')['starts']
            exchange(bytes.fromhex('3101a1025c000000')); start=time.monotonic(); exact=[]; samples=[]; auto_clear=None
            for i in range(100):
                label=f'fault-{cycle}-{i:03d}'; s=state(label); shot(label)
                samples.append(dict(s,monotonic=time.monotonic()))
                if s['starts']<=prior_starts:
                    time.sleep(.05)
                    continue
                crop=Image.open(out/(label+'-hud.png')).convert('RGB').crop((36,54,444,186))
                try:
                    frame=decode_frame(crop)
                    if np.array_equal(np.asarray(crop),np.asarray(expected_frame(frame).convert('RGB'))):exact.append(frame)
                except ValueError:pass
                # Read-only snapshots may observe the error assignment before
                # native cleanup finishes; wait for its terminal phase.
                if s['error'] and s['phase'] in (3,4):
                    assert s['error']==12 and s['phase']==3 and s['frames']==24,s
                    assert s['private_owners']==s['live_gpu_images']==s['owned_bytes']==0,s
                    if os.environ.get('AUTONATIVE_AUTOCLEAR_TEST')=='1':
                        began=time.monotonic()
                        for attempt in range(30):
                            name=f'fault-{cycle}-autoclear-{attempt:02d}';shot(name);differences={}
                            for display in ('hud','cluster'):
                                a=np.asarray(Image.open(out/f'baseline-{display}.png').convert('RGB'))
                                b=np.asarray(Image.open(out/f'{name}-{display}.png').convert('RGB'))
                                differences[display]=int(np.any(a!=b,axis=2).sum())
                            if not any(differences.values()):
                                auto_clear=dict(label=name,seconds_after_fault_observation=time.monotonic()-began,
                                                changed_pixels=differences,before_external_stop=True)
                                break
                            time.sleep(.1)
                        assert auto_clear,'Native fault did not clear both displays before external STOP'
                    break
                time.sleep(.15)
            else:raise AssertionError('Injected failure not observed')
            assert exact,'No custom frame observed before fault'
            exchange(bytes.fromhex('3102a102'));time.sleep(3);shot(f'fault-{cycle}-cleared')
            stopped=state(f'fault-{cycle}-stopped');_,heap=snapshot(f'fault-{cycle}-cleared')
            diffs={}
            for display in ('hud','cluster'):
                a=np.asarray(Image.open(out/f'baseline-{display}.png').convert('RGB'))
                b=np.asarray(Image.open(out/f'fault-{cycle}-cleared-{display}.png').convert('RGB'))
                diffs[display]=int(np.any(a!=b,axis=2).sum())
            assert not any(diffs.values()),diffs
            cycles.append(dict(cycle=cycle,exact_frames=sorted(set(exact)),samples=samples,
                               stopped=stopped,heap=heap,cleanup_changed_pixels=diffs,
                               elapsed=time.monotonic()-start,automatic_clear=auto_clear))
        assert cycles[1]['stopped']['starts']>cycles[0]['stopped']['starts']
    except BaseException as exc:
        errors.append(repr(exc));raise
    finally:
        try:exchange(bytes.fromhex('3102a102'));time.sleep(3);shot('fault-final-cleared')
        except Exception as exc:errors.append('cleanup '+repr(exc))
        q.close()
        (out/'fault-recovery.json').write_text(json.dumps(dict(cycles=cycles,baseline_heap=before,errors=errors,
          scope='Injected application failure before frame24 mutation; not arbitrary GPU/allocator failure coverage'),indent=2)+'\n')
