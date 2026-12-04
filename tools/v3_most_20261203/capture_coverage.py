"""Read original classic PCAPs and ZIP members for Jacinto SocketIPC coverage.

No capture/network operations. No application parsing of unrelated traffic.
Unsupported containers/link layers are explicit gaps, never negative evidence.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import ipaddress
import json
from pathlib import Path
import struct
import subprocess
import zipfile

PEER = '160.48.199.253'
MAX_FILE = 256*1024*1024


def packets(data):
    formats = {b'\xd4\xc3\xb2\xa1':('<',1000), b'\xa1\xb2\xc3\xd4':('>',1000),
               b'\x4d\x3c\xb2\xa1':('<',1), b'\xa1\xb2\x3c\x4d':('>',1)}
    if data[:4] not in formats: raise ValueError('unsupported_container')
    endian, scale = formats[data[:4]]
    if len(data) < 24: raise ValueError('truncated_global_header')
    _, _, _, _, snap, link = struct.unpack_from(endian+'HHIIII', data, 4)
    pos, number = 24, 0
    while pos < len(data):
        if len(data)-pos < 16: raise ValueError('truncated_packet_header')
        sec, fraction, cap, wire = struct.unpack_from(endian+'IIII',data,pos)
        number += 1; offset = pos; pos += 16
        if cap > snap or cap > wire or cap > 16*1024*1024: raise ValueError('invalid_capture_length')
        if pos+cap > len(data): raise ValueError('truncated_packet_data')
        yield dict(number=number, offset=offset, timestamp_ns=sec*10**9+fraction*scale,
                   captured=cap, original=wire, link=link), data[pos:pos+cap]
        pos += cap


def ipv4(raw, link):
    if link == 1:
        if len(raw)<14: return None
        p, typ = 14, int.from_bytes(raw[12:14],'big')
        while typ in (0x8100,0x88a8,0x9100):
            if len(raw)<p+4: return None
            typ=int.from_bytes(raw[p+2:p+4],'big'); p+=4
        if typ != 0x800: return None
    elif link == 101: p=0
    elif link == 0:
        if len(raw)<4 or int.from_bytes(raw[:4],'little') != 2: return None
        p=4
    else: raise ValueError('unsupported_link:'+str(link))
    ip=raw[p:]
    if len(ip)<20 or ip[0]>>4 != 4: return None
    ih=(ip[0]&15)*4; total=int.from_bytes(ip[2:4],'big')
    if ih<20 or total<ih: return None
    src,dst=[str(ipaddress.IPv4Address(ip[x:x+4])) for x in (12,16)]
    return dict(src=src,dst=dst,protocol=ip[9],fragment=int.from_bytes(ip[6:8],'big')&0x3fff,
                truncated=len(ip)<total, body=ip[ih:total])


def reassemble(segments):
    """One directional generation. Never concatenate across gaps/conflicts.

    A SYN establishes a stream origin. Missing SYN is a framing boundary gap,
    even when all observed bytes are contiguous. Returns bytes only on proof.
    """
    syn = [x for x in segments if x['flags']&2]
    origin = (syn[0]['seq']+1)&0xffffffff if syn else None
    if origin is None:
        nonempty=[s for s in segments if s['data']]
        origin=nonempty[0]['seq'] if nonempty else 0
    ordered=sorted(segments,key=lambda x:((x['seq']+bool(x['flags']&2)-origin)&0xffffffff,x['packet']))
    result=bytearray(); refs=[]; gaps=[]; conflicts=0; retrans=0
    for s in ordered:
        content=s['data']
        if not content:continue
        off=(s['seq']+bool(s['flags']&2)-origin)&0xffffffff
        if off>len(result):
            gaps.append(dict(start=len(result),end=off,packet=s['packet']))
            # A gap is a hard decoding boundary; remaining packets stay in PCAP.
            break
        overlap=min(len(content),len(result)-off)
        if overlap:
            retrans+=1
            if result[off:off+overlap]!=content[:overlap]:conflicts+=1
        if overlap<len(content):
            refs.append(dict(stream_offset=len(result),bytes=len(content)-overlap,
                             packet=s['packet'],pcap_offset=s['pcap_offset'],timestamp_ns=s['timestamp_ns'],
                             tcp_payload_skip=overlap))
            result.extend(content[overlap:])
    truncated=sum(s['truncated'] for s in segments)
    return dict(syn_seen=bool(syn),fin_seen=any(s['flags']&1 for s in segments),
                reset_seen=any(s['flags']&4 for s in segments),gaps=gaps,
                retransmissions_or_overlaps=retrans,conflicting_overlaps=conflicts,
                truncated_packets=truncated,contiguous_prefix_bytes=len(result),provenance=refs,
                decode_eligible=bool(syn) and not gaps and not conflicts and not truncated),bytes(result)


def inspect(data):
    out=dict(packets=0,capture_truncated_packets=0,peer_packets=0,target_tcp_packets=0,
             peer_fragments=0,links=[],first_timestamp_ns=None,last_timestamp_ns=None,flows=[],errors=[])
    links=set(); flows=defaultdict(list); others=Counter()
    try:
        for meta,raw in packets(data):
            out['packets']+=1; links.add(meta['link'])
            out['capture_truncated_packets']+=meta['captured']<meta['original']
            if out['first_timestamp_ns'] is None:out['first_timestamp_ns']=meta['timestamp_ns']
            out['last_timestamp_ns']=meta['timestamp_ns']
            ip=ipv4(raw,meta['link'])
            if not ip:continue
            others[(ip['src'],ip['dst'])]+=1
            if PEER not in (ip['src'],ip['dst']):continue
            out['peer_packets']+=1
            if ip['fragment']:
                out['peer_fragments']+=1;continue
            b=ip['body']
            if ip['protocol']!=6 or len(b)<20:continue
            sp,dp,seq=struct.unpack_from('>HHI',b)
            if 5555 not in (sp,dp):continue
            out['target_tcp_packets']+=1
            h=(b[12]>>4)*4
            if h<20 or h>len(b):out['errors'].append('malformed_target_tcp');continue
            key=(ip['src'],sp,ip['dst'],dp)
            flows[key].append(dict(seq=seq,flags=b[13],data=b[h:],packet=meta['number'],
                pcap_offset=meta['offset'],timestamp_ns=meta['timestamp_ns'],
                truncated=ip['truncated'] or meta['captured']<meta['original']))
    except ValueError as e:out['errors'].append(str(e))
    out['links']=sorted(links)
    out['ip_pairs']=[dict(source=k[0],destination=k[1],packets=n) for k,n in others.most_common()]
    streams=[]
    for key,segments in flows.items():
        # A first observed SYN after midstream data starts a separate generation.
        # Never let earlier unaligned bytes acquire that later boundary witness.
        # Subsequent repeated SYN sequence is not a new generation.
        generations=[]; current=[]; syn_seq=None
        for s in segments:
            if s['flags']&2 and current and (syn_seq is None or syn_seq!=s['seq']):
                generations.append(current);current=[]
            if s['flags']&2:syn_seq=s['seq']
            current.append(s)
        if current:generations.append(current)
        for i,g in enumerate(generations):
            row,stream=reassemble(g)
            row.update(source=key[:2],destination=key[2:],generation=i,packets=len(g))
            out['flows'].append(row);streams.append(stream)
    return out,streams


def sources(root):
    names=subprocess.check_output(['rg','--files','--hidden','-g','*.pcap','-g','*.pcapng','-g','*.cap','-g','*.zip','outputs','work'],cwd=root,text=True).splitlines()
    for name in names:
        p=root/name
        if p.suffix=='.zip':
            try:
                with zipfile.ZipFile(p) as z:
                    for member in z.infolist():
                        if Path(member.filename).suffix.lower() in ('.pcap','.pcapng','.cap'):
                            if member.file_size>MAX_FILE:
                                yield name+'!'+member.filename,None,'size_bound'
                            else:yield name+'!'+member.filename,z.read(member),'zip_member'
            except (OSError,zipfile.BadZipFile,RuntimeError) as e:
                yield name,None,'archive_error:'+str(e)
        elif p.stat().st_size<=MAX_FILE:yield name,p.read_bytes(),'loose'
        else:yield name,None,'size_bound'


def run(root,outdir):
    outdir.mkdir(parents=True,exist_ok=True)
    unique={}; unavailable=[]; count=0
    for name,data,kind in sources(root):
        if data is None:unavailable.append(dict(path=name,reason=kind));continue
        count+=1; digest=hashlib.sha256(data).hexdigest()
        if digest in unique:unique[digest]['sources'].append(dict(path=name,kind=kind));continue
        row,streams=inspect(data)
        row.update(sha256=digest,bytes=len(data),sources=[dict(path=name,kind=kind)])
        unique[digest]=row
        for i,(flow,stream) in enumerate(zip(row['flows'],streams)):
            if flow['decode_eligible']:
                target=outdir/(digest+'-'+str(i)+'.stream')
                target.write_bytes(stream);flow['stream_file']=target.name
    report=dict(source_files_and_members=count,unique_captures=len(unique),unavailable=unavailable,
                captures=list(unique.values()),target_tcp_packets=sum(r['target_tcp_packets'] for r in unique.values()),
                scope='Loose classic PCAPs and named PCAP members of top-level ZIPs; nested/mapped payload archives are not independently re-expanded. Existing retention audit reports zero archive-only PCAP hashes.')
    (outdir/'capture-coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='captures'}))
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run(a.root,a.out)
