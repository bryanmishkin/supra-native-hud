#!/usr/bin/env python3
"""Reconcile retained endpoint evidence without rerunning closed native tests.

Absence within these finite tables is not receiver-wide absence. Upstream C05
fields are sender-side static evidence, never a claim of Supra admission.
"""
import argparse
import hashlib
import json
from pathlib import Path


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();root=a.workspace.resolve();records=[]
    def read(name,pin=None):
        path=root/name;digest=sha(path)
        if pin:assert digest==pin,(name,digest)
        records.append(dict(path=name,sha256=digest,bytes=path.stat().st_size,evidence='retained historical evidence; reread, not re-executed'))
        return json.loads(path.read_text())
    contract=read('outputs/v3-most-native-2026-12-03/contract-audit.json')
    rs=contract['receiver_scope']
    native=read(rs['native_registry_source'],rs['native_registry_sha256'])
    live=read(rs['initialized_registry_source'],rs['initialized_registry_sha256'])
    observed=contract['prior_observation']
    assert sha(root/observed['path'])==observed['sha256']
    snapshots=[json.loads(line) for line in (root/observed['path']).read_text().splitlines() if line.startswith('{')]
    assert len(snapshots)==1
    regs=snapshots[0]
    count=sum(len(x) for x in regs['snapshots'])
    drawing=[r for s in regs['snapshots'] for r in s if r['key']>>8 in (0x81,0x82)]
    assert count==112 and not drawing
    adapters=read('outputs/v3-receiver-adapters-2026-12-03/native-inventory.json')
    queue=read('outputs/v3-receiver-queue-2026-12-03/native-run-02.json')
    registry=read('outputs/v3-most-backend-2026-12-03/registry-report.json')
    expected='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
    assert adapters['code_sha256']==queue['code_sha256']==expected
    assert len(adapters['rows'])==adapters['count']==502
    assert queue['accepted'] and not registry['actual_supra_drawing_destination_found']
    source=root/'work/nbtevo-hud-sport-20261220'
    source_files=[dict(path='src/'+name,sha256=sha(source/'src'/name)) for name in ('bitmap.c','bitmap.h','shiftlight.c','dsi.c','hud.c','hud.h')]
    result=dict(evidence_scope=__doc__,sources=records,upstream=dict(commit='a952156a4255cc45b859c33d9484ff01d770e33f',files=source_files),
      reused_registry=dict(services=rs['platform2_registered_service_ids'],initialized_matches=live['matches_native_platform2_registry'],
        snapshot_rows=count,drawing_rows=drawing,snapshot_sha256=observed['sha256'],
        limitation='Finite retained session, not connection-start history or all-lifecycle absence'),
      reused_receiver_coverage=dict(descriptors=adapters['count'],receive_owners=adapters['incoming'],null_receive=adapters['null_receivers'],
        graphics_table=adapters['table'],function_processor_table=adapters['aux_table'],
        side_queue_accepted=queue['accepted'],side_queue_scope=queue['owner_scope'],
        limitation='Typed communication and enumerated service tables only; not complete transitive coverage of all IPC/driver paths'),
      transport_comparison=[
        dict(feature='C05 ImageAddBitmap',source='shiftlight.c:403-532',sender='FBlock82/instance0; handle,x,y as BE16; 4 control bytes; RLE data',supra='No registered receiver C05 handler/owner established'),
        dict(feature='type83 dimensions',source='shiftlight.c:455-486',sender='bit7 adds BE16 width,height; rest padded to8 bytes',supra='F80-specific receiver comment, not an exact008 parser contract'),
        dict(feature='segmentation',source='shiftlight.c:533-581',sender='Up to438 data bytes, header[7]=1-based segment, header[8]=total; max255',supra='No exact008 reassembler/owner or completion operation established'),
        dict(feature='pixel order',source='bitmap.c:150-243',sender='Default ABGR32; selectable ARGB32; trailing zero padding',supra='Bridge selects ARGB32; result must be verified against GPU pixels, not inferred from format name'),
        dict(feature='transmission',source='dsi.c:175-204',sender='tx field serialized through native DSI client',supra='Retained factory initializer selects type4; type1 equivalence and receiver delivery unestablished'),
        dict(feature='completion',source='shiftlight.c:2140-2187',sender='ImageGetSize used as queue-drain witness on reported F80',supra='No receiver C04 handler; not a Supra completion fence'),
        dict(feature='surfaces',source='shiftlight.c:2188-2200',sender='F80 handles19/20 with250x116, frame16',supra='No Supra owner/constructor mapping; not substituted for408x132 TestBmp'),
        dict(feature='canvas',source='bitmap.h:12-18',sender='Maximum320x200; bmp_init clamps width',supra='Host bridge explicitly expands maximum to408x132; unchanged encoder implementation')],
      stock_receiver_test=dict(executed=False,reason='No justified endpoint/owner/consumer chain; do not send C05 to an unrelated SOME/IP method'),
      unresolved='Stock admission/adapter from actual MOST82 destination through C05/C04 ownership to Supra HUD renderer. Neither shared RLE decoding nor generic SocketIPC traffic closes this edge.',
      stock_classification='E',universal_absence_claim=False,
      library_checkpoint_gap='Compatibility report, evidence ZIP and scene-selector report unavailable through this session tools/local files; prompt conclusions used only as user-provided checkpoint, not independently audited bundle.')
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('stock_classification','stock_receiver_test','unresolved')},indent=2))


if __name__=='__main__':main()
