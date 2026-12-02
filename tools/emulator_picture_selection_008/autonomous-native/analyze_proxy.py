#!/usr/bin/env python3
"""Audit actual isolated SPI streams, not merely the transformer's success flag."""
import argparse, hashlib, json, subprocess, sys, zlib
from pathlib import Path


def audit(run):
    base=run/'work/supra-mid/run';launch=json.loads((base/'link-proxy.launch.json').read_text())
    provenance={}
    config_path=base/'link-proxy.config.json' if (base/'link-proxy.config.json').exists() else Path(launch['config'])
    if launch.get('config_sha256'):
        provenance['config']=hashlib.sha256(config_path.read_bytes()).hexdigest()==launch['config_sha256']
    for name,wanted in launch.get('source_sha256',{}).items():
        source=base/f'link-proxy.{name}-source.py'
        provenance[name]=source.exists() and hashlib.sha256(source.read_bytes()).hexdigest()==wanted
    if provenance and not all(provenance.values()):raise ValueError('Archived proxy source/config hash mismatch')
    config=json.loads(config_path.read_text())
    original=Path(launch['original']+'.in');proxy=Path(launch['proxy']+'.in')
    report_path=Path(launch['proxy']+'.report.json')
    receipt=json.loads(report_path.read_text()) if report_path.exists() else dict(errors=None,pending_bytes=None,transform=None)
    a=original.read_text().splitlines(True);b=proxy.read_text().splitlines(True)
    changed=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    result=dict(archived_source_hash_verification=provenance,original_lines=len(a),proxy_lines=len(b),equal_line_count=len(a)==len(b),unforwarded_source_tail=a[len(b):],unexpected_proxy_tail=b[len(a):],changed_lines_one_based=[i+1 for i in changed],proxy_completion_report_available=report_path.exists(),proxy_errors=receipt['errors'],pending_bytes=receipt['pending_bytes'],mode='passthrough' if (config.get('passthrough') or not config.get('enabled',True)) else 'captured-record-substitution',scope='Isolated emulated SPI peripheral mediation; not HU external admission or vehicle deployment')
    if (config.get('passthrough') or not config.get('enabled',True)):
        result['verified']=original.read_bytes()==proxy.read_bytes() and receipt['errors'] in (None, [])
        return result
    image=Path(config['image']);image_hash=hashlib.sha256(image.read_bytes()).hexdigest()
    if image_hash!='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e':raise ValueError('Wrong exact008 source image')
    decoded=[]
    for label,file in [('original',original),('proxy',proxy)]:
        target=run/'scene'/f'independent-{label}-link.json'
        subprocess.run([sys.executable,str(Path(__file__).with_name('decode_cc_link.py')),'--link',str(file),'--image',str(image),'--output',str(target)],check=True,stdout=subprocess.DEVNULL)
        decoded.append(json.loads(target.read_text()))
    old,new=(d['warning_records'] for d in decoded)
    changed_records=[i for i,(x,y) in enumerate(zip(old,new)) if x['wire_payload']!=y['wire_payload'] or x['header']!=y['header']]
    if 'payload_hex' in config:payload=bytes.fromhex(config['payload_hex'])
    else:
        source=Path(config['capture_report']).read_bytes()
        if hashlib.sha256(source).hexdigest()!=config['capture_report_sha256']:raise ValueError('Capture provenance hash mismatch')
        payload=bytes.fromhex(json.loads(source)['warning_records'][config.get('capture_record',0)]['wire_payload'])
    exact_replacement=len(changed_records)==1 and bytes.fromhex(new[changed_records[0]]['wire_payload'])==payload and hashlib.sha256(payload).hexdigest()==config['payload_sha256']
    allowed={}
    if len(changed_records)==1:
        for origin in old[changed_records[0]]['origin'][6:]:allowed.setdefault(origin['packet'],set()).add(origin['frame_byte'])
        for positions in allowed.values():positions.update(range(60,64))
    current=[];packet=0;violations=[];changed_frames=[]
    for i,line in enumerate(a):
        if not line.startswith('x '):
            if i<len(b) and line!=b[i]:violations.append(dict(line=i+1,reason='Non-SPI line changed'))
            continue
        raw=bytes.fromhex(line[2:])
        if len(raw)!=16:
            current=[]
            if i<len(b) and line!=b[i]:violations.append(dict(line=i+1,reason='Non-frame SPI line changed'))
            continue
        current.append(i)
        if len(current)!=4:continue
        before=b''.join(bytes.fromhex(a[j][2:]) for j in current)
        after=b''.join(bytes.fromhex(b[j][2:]) for j in current) if all(j<len(b) and b[j].startswith('x ') for j in current) else b''
        current=[]
        if len(after)!=64:violations.append(dict(packet=packet,reason='Missing output frame'));packet+=1;continue
        before=b''.join(before[j:j+4][::-1] for j in range(0,64,4));after=b''.join(after[j:j+4][::-1] for j in range(0,64,4))
        differences={j for j in range(64) if before[j]!=after[j]}
        if differences:
            valid=zlib.crc32(after[:60])==int.from_bytes(after[60:],'big')
            changed_frames.append(dict(packet=packet,changed_bytes=sorted(differences),crc_valid=valid))
            if not differences<=allowed.get(packet,set()) or not valid:violations.append(dict(packet=packet,reason='Out-of-scope byte or invalid CRC'))
        packet+=1
    result.update(warning_record_counts=[len(old),len(new)],changed_record_indices=changed_records,exact_captured_replacement=exact_replacement,changed_frames=changed_frames,untouched_traffic_violations=violations,proxy_record_crc_failures=decoded[1]['record_crc_failures'],proxy_packet_crc_failures=decoded[1]['packet_crc_failures'],original_packet_crc_failures=decoded[0]['packet_crc_failures'],transform_report=receipt['transform'])
    result['verified']=result['equal_line_count'] and exact_replacement and len(old)==len(new) and not violations and receipt['errors'] in (None, []) and receipt['pending_bytes'] in (None,0) and decoded[1]['record_crc_failures']==decoded[0]['record_crc_failures'] and decoded[1]['packet_crc_failures']==decoded[0]['packet_crc_failures']
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.run.resolve());a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(0 if r['verified'] else 2)
