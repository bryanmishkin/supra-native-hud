#!/usr/bin/env python3
"""Inspect original observer files. Never infer unrecorded shutdown/wake history."""
import argparse
import hashlib
import json
from pathlib import Path
NAMES=['WakeUp','Master','Application','Entertainment','EntertainmentLeft','EntertainmentRight','ReadyForShutdown','SleepDelay','PreparePointOfNoReturn','Exit','Delay','DelayReadyForShutdown','Garage','Transport','PowerDown','Flash','BootLoader','CDInsert','RSEFondLocked','RSEFondLockedLeft','RSEFondLockedRight','RSEFondLockedBoth','KISU','KISUReadyForShutdown','SystemReset','SystemErrorReset','BootLoaderReset','BootLoaderErrorReset','BIOSReset','BIOSErrorReset','ECUReset','ECUErrorReset','ApplicationReset','ApplicationErrorReset','TempShutdown','KISUReadyForShutdownUserOff','CarSharing','Wohnen','Goodbye']

def inspect(root):
    root=Path(root);errors=[];files=[]
    def read(name,limit):
        path=root/name
        if path.is_symlink() or not path.is_file():raise ValueError('Missing or non-regular '+name)
        if path.stat().st_size>limit:raise ValueError('Oversize '+name)
        data=path.read_bytes();files.append(dict(filename=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()));return data
    identity=json.loads(read('identity.json',4096))
    if identity.get('schema')!=1 or identity.get('service')!='PowerStateController.DSYSNBTLifecycleInfo' or identity.get('version')!='3.4':raise ValueError('Unknown identity contract')
    raw=read('events.jsonl',1048576);events=[];trailing=0;lastserial=0;lasttime=0
    for i,line in enumerate(raw.splitlines(keepends=True),1):
        if not line.endswith(b'\n'):trailing+=len(line);errors.append('partial final event line');continue
        try:
            event=json.loads(line)
            payload=bytes.fromhex(event['raw_hex'])
            if len(payload)!=event['copied'] or event['copied']>32 or event['bytes']<event['copied']:raise ValueError('payload bounds')
            if event['serial']<=lastserial or event['mono_ns']<lasttime:raise ValueError('order regression')
            valid=(event['event']=='notification' and event['connected'] and event['type']==0x202 and event['attribute']==0xc0000000 and event['bytes']==4 and len(payload)==4 and int.from_bytes(payload,'little')<39)
            if valid!=event['valid_mode']:raise ValueError('mode validity disagreement')
            if valid and event['mode']!=int.from_bytes(payload,'little'):raise ValueError('mode decode disagreement')
            lastserial=event['serial'];lasttime=event['mono_ns'];events.append(event)
        except (ValueError,KeyError,TypeError) as error:errors.append(f'line {i}: {error}')
    summary=None
    try:
        summary=json.loads(read('summary.json',4096))
        if summary.get('schema')!=1 or summary.get('run')!=identity['run']:raise ValueError('summary identity mismatch')
        if summary['records']!=len(events):errors.append('record count mismatch')
        if summary['attempted']!=summary['records']+summary['pipe_dropped']+summary['unwritten'] and not summary['framing_errors']:errors.append('attempt count mismatch')
    except (ValueError,KeyError) as error:errors.append('no valid completion: '+str(error));summary=None
    states=[dict(serial=e['serial'],generation=e['generation'],mono_ns=e['mono_ns'],utc_ns=e['utc_ns'],mode=e['mode'],name=NAMES[e['mode']]) for e in events if e['valid_mode']]
    shutdown=[e for e in states if e['mode'] in (6,7,8,9,14,34,35,38)]
    app_after=bool(shutdown and any(e['mode']==2 and e['serial']>shutdown[0]['serial'] for e in states))
    gap=sum(max(0,b['serial']-a['serial']-1) for a,b in zip(events,events[1:]))+(events[0]['serial']-1 if events else 0)
    return dict(schema=1,run=identity['run'],files=files,events=len(events),states=states,errors=errors,partial_tail_bytes=trailing,serial_gaps=gap,completion=summary,local_process_completion_verified=bool(summary and summary['child_reaped']),recording_lossless_at_exposed_boundary=bool(summary and not errors and not any(summary[k] for k in ('pipe_dropped','unwritten','framing_errors','output_errors','payloads_truncated'))),subscription_witness=bool(states),first_notification_may_be_cached=True,shutdown_named_states_observed=bool(shutdown),application_after_shutdown_named_state_observed=app_after,whole_hu_power_cycle_proven=False,electrical_sleep_proven=False,native_prefilter_rejections='unknown; reused client does not expose rejected native envelopes',history_scope='Only this finite observer lifetime. A newly launched observer after a HU restart cannot reconstruct the missing wake transition.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=inspect(a.directory)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('events','subscription_witness','local_process_completion_verified','recording_lossless_at_exposed_boundary','shutdown_named_states_observed','application_after_shutdown_named_state_observed','errors')}))
