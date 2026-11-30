#!/usr/bin/env python3
"""Run two native classifiers on every complete packet in retained classic PCAPs.
No network. Reports incomplete files; never equates traffic silence with clearance.
"""
import argparse,collections,ctypes,hashlib,json,struct,zipfile
from pathlib import Path
CODES=['ignore','own','factory','unknown']

def library(p):
    lib=ctypes.CDLL(str(p.resolve()));fn=lib.classify
    fn.argtypes=[ctypes.POINTER(ctypes.c_ubyte),ctypes.c_size_t,ctypes.c_size_t,ctypes.c_uint,ctypes.c_uint,ctypes.c_uint];fn.restype=ctypes.c_int
    return fn

def replay(b,old,new):
    endian={b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>'}.get(b[:4])
    if not endian or len(b)<24:return {'error':'unsupported or truncated global header','complete_packets':0}
    major,minor,zone,sig,snap,link=struct.unpack_from(endian+'HHiIII',b,4)
    if (major,minor)!=(2,4) or link!=1 or not 0<snap<=65535:return {'error':'unsupported capture format','complete_packets':0}
    pos=24;counts=collections.Counter();error=None
    while pos<len(b):
        if len(b)-pos<16:error='truncated record header';break
        sec,usec,cap,wire=struct.unpack_from(endian+'IIII',b,pos);pos+=16
        if cap>snap or cap>wire or usec>=1000000 or len(b)-pos<cap:error='incomplete or invalid record';break
        p=b[pos:pos+cap];pos+=cap;a=(ctypes.c_ubyte*cap).from_buffer_copy(p)
        x=old(a,cap,wire,0x7f000001,65535,0xa030c760);y=new(a,cap,wire,0x7f000001,65535,0xa030c760)
        counts[(CODES[x],CODES[y])]+=1
    return {'error':error,'complete_packets':sum(counts.values()),'classification_transitions':{'->'.join(k):v for k,v in sorted(counts.items())}}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    old,new=library(a.old),library(a.new);files={};excluded=[]
    for zpath in sorted(a.directory.glob('*.zip')):
        with zipfile.ZipFile(zpath) as z:
            for n in z.infolist():
                if not n.filename.lower().endswith(('.pcap','.pcapng')):continue
                label=zpath.name+'::'+n.filename
                if n.file_size>64*1024*1024:excluded.append({'member':label,'reason':'size bound'});continue
                b=z.read(n);h=hashlib.sha256(b).hexdigest()
                if h in files:files[h]['copies'].append(label);continue
                files[h]={'copies':[label],'sha256':h,'bytes':len(b),**replay(b,old,new)}
    totals=collections.Counter()
    for x in files.values():totals.update(x.get('classification_transitions',{}))
    summary={'unique_pcaps':len(files),'total_pcap_members':sum(len(x['copies']) for x in files.values()),'complete_files':sum(x['error'] is None for x in files.values()),'incomplete_or_unsupported':sum(x['error'] is not None for x in files.values()),'complete_packet_records':sum(x['complete_packets'] for x in files.values()),'transitions':dict(totals),'excluded':len(excluded)}
    # No previously conservative classification may be weakened by expansion.
    weaken=sum(v for k,v in totals.items() if k.split('->')[0] in ('factory','unknown') and k.split('->')[1] in ('own','ignore'))
    summary['weakened_revocations']=weaken
    result={'summary':summary,'files':list(files.values()),'excluded':excluded,'limitation':'Whole top-level ZIP member corpus currently recovered locally, not an exhaustive Drive-wide corpus. Sentinel own endpoint isolates classifier; no background-credit/installed-runtime replay. Partial captures count complete PCAP records only; no claim of full state or start boundary.'}
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(summary,indent=2));assert weaken==0
if __name__=='__main__':main()
