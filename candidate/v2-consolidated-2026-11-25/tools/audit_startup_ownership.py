#!/usr/bin/env python3
"""Read-only audit of existing B006/B00E session and resource evidence.
Never connects; never invents a missing response, frame boundary or ownership.
"""
import argparse, collections, hashlib, json, struct, zipfile
from pathlib import Path
from extract_someip_pcap import extract
from audit_factory_coverage import spans_for_message

SERVICES={0xb006,0xb00e}
CLUSTER='160.48.199.96'
HU='160.48.199.119'

def messages(s):
    b=s['data'];pos=0
    while pos<len(b):
        svc,m,n,c,q,p,i,k,r=struct.unpack_from('>HHIHHBBBB',b,pos);end=pos+n+8
        yield svc,m,c,q,p,i,k,r,pos,end,b[pos+16:end]
        pos=end

def response_config(b):
    # Same envelope previously decoded from captured successful create replies.
    if len(b)<8:raise ValueError('short config')
    h,n=struct.unpack_from('>II',b)
    if n!=len(b)-8:raise ValueError('config length mismatch')
    at=8;entries=[]
    while at<len(b):
        if len(b)-at<8:raise ValueError('short variant')
        size,tag=struct.unpack_from('>II',b,at);at+=8
        if size>len(b)-at:raise ValueError('truncated variant')
        v=b[at:at+size];at+=size
        entries.append({'tag':tag,'size':size,'sha256':hashlib.sha256(v).hexdigest()})
        if tag==33 and size==18:
            a,typ,count,offset,x,y,rle24,rle32,png,jpg=struct.unpack('>BBIIHHBBBB',v)
            if typ<=11 and all(x in (0,1) for x in (rle24,rle32,png,jpg)):
                entries[-1]['bitmap_advertisement']={'kind':a,'resource_type':typ,'resource_count':count,'base_id':offset,'dimensions':[x,y],'rle32':bool(rle32)}
    return {'handle':h,'variants':entries,'body_sha256':hashlib.sha256(b).hexdigest()}

def audit_capture(raw):
    cap=extract(raw,max_bytes=64*1024*1024,max_packets=65536)
    pending=collections.defaultdict(list);responses=collections.defaultdict(list)
    handles=collections.Counter();uploads=collections.Counter();bad_uploads=[];ignored=[];counts=collections.Counter();all_create=[]
    for s in cap['streams']:
        if s['parse_error']:
            ignored.append({'flow':s['flow'],'reason':s['parse_error']});continue
        flow=s['flow'];src=tuple(flow[:2]);dst=tuple(flow[2:]);
        # Restrict to known HU/cluster endpoint pair; do not infer identity of other services.
        if {src[0],dst[0]}!={CLUSTER,HU}:continue
        for svc,m,c,q,p,i,k,r,start,end,b in messages(s):
            if svc not in SERVICES:continue
            counts[(svc,m,k)]+=1
            if m==1 and k in (0,128,129):
                endpoints=(src,dst) if k==0 else (dst,src)
                _,ts=spans_for_message(s['byte_spans'],start,end)
                key=(endpoints,svc,c,q,p,i)
                row={'kind':k,'return_code':r,'body_bytes':len(b),'body_sha256':hashlib.sha256(b).hexdigest(),'complete_us':ts,'stream_sha256':s['sha256'],'offset':start}
                if k==128 and r==0:
                    try:row['configuration']=response_config(b)
                    except ValueError as e:row['configuration_error']=str(e)
                (pending if k==0 else responses)[key].append(row)
            if k==0 and ((svc==0xb006 and m in (2,3,4,7,8,9,14)) or (svc==0xb00e and m in (2,3,4,7,8,9,11))) and len(b)>=4:
                h=struct.unpack_from('>I',b)[0];handles[(svc,m,h)]+=1
            if k==0 and m==3:
                try:
                    if len(b)<22:raise ValueError('short resource')
                    h,rid,t,n,v=struct.unpack_from('>IIBII',b)
                    if n!=len(b)-17 or b[4:9]!=b[17:22]:raise ValueError('resource envelope mismatch')
                    uploads[(svc,h,t,v)]+=1
                except ValueError as e:bad_uploads.append({'service':f'{svc:04x}','stream_sha256':s['sha256'],'offset':start,'reason':str(e)})
    for key in sorted(set(pending)|set(responses)):
        req=pending[key];rep=responses[key];ep,svc,c,q,p,i=key
        if len(req)>1 or len(rep)>1:status='ambiguous_repeated_transaction'
        elif not req:status='reply_without_request'
        elif not rep:status='request_without_reply'
        elif rep[0]['complete_us']<req[0]['complete_us']:status='capture_time_order_unverified'
        elif rep[0]['kind']!=128 or rep[0]['return_code']!=0:status='rejected'
        elif 'configuration' not in rep[0]:status='acknowledged_unparsed'
        else:status='correlated_success'
        all_create.append({'service':f'{svc:04x}','connection':[list(x) for x in ep],'client':c,'session':q,'protocol':p,'interface':i,'status':status,'requests':req,'responses':rep})
    return {'packets':cap['packets'],'streams':len(cap['streams']),'unparsed_streams':ignored,'create_transactions':all_create,'message_counts':[{'service':f'{s:04x}','method':m,'kind':k,'count':n} for (s,m,k),n in sorted(counts.items())],'handle_prefix_counts':[{'service':f'{s:04x}','method':m,'handle_prefix':h,'count':n} for (s,m,h),n in sorted(handles.items())],'valid_resource_upload_envelopes':[{'service':f'{s:04x}','handle':h,'type':t,'variant':v,'count':n} for (s,h,t,v),n in sorted(uploads.items())],'unparsed_resource_uploads':bad_uploads}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',type=Path);p.add_argument('corpus_index',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    corpus=json.loads(a.corpus_index.read_text());rows=[];statuses=collections.Counter();configs=collections.Counter();uploads=collections.Counter();handles=collections.Counter()
    for x in corpus['files']:
        archive,member=x['copies'][0].split('::',1)
        with zipfile.ZipFile(a.archives/archive) as z:raw=z.read(member)
        assert hashlib.sha256(raw).hexdigest()==x['sha256']
        try:r=audit_capture(raw)
        except ValueError as e:r={'extraction_error':str(e)}
        r.update(pcap_sha256=x['sha256'],source=x['copies'][0]);rows.append(r)
        for t in r.get('create_transactions',[]):
            statuses[(t['service'],t['status'])]+=1
            for rep in t['responses']:
                if 'configuration' in rep:
                    q=rep['configuration'];configs[(t['service'],q['handle'],q['body_sha256'],t['status'])]+=1
        for t in r.get('valid_resource_upload_envelopes',[]):uploads[(t['service'],t['handle'],t['type'],t['variant'])]+=t['count']
        for t in r.get('handle_prefix_counts',[]):handles[(t['service'],t['handle_prefix'])]+=t['count']
    summary={'captures':len(rows),'fully_extracted':sum('extraction_error' not in r for r in rows),'captures_with_unparsed_streams':sum(bool(r.get('unparsed_streams')) for r in rows),'create_status_counts':[{'service':s,'status':k,'count':n} for (s,k),n in sorted(statuses.items())],'config_response_counts':[{'service':s,'handle':h,'configuration_sha256':b,'status':k,'count':n} for (s,h,b,k),n in sorted(configs.items())],'upload_counts':[{'service':s,'handle':h,'type':t,'variant':v,'count':n} for (s,h,t,v),n in sorted(uploads.items())],'handle_prefix_counts':[{'service':s,'handle_prefix':h,'count':n} for (s,h),n in sorted(handles.items())],'independently_owned_windshield_surface_proven':False,'drawing_authorized':False}
    out={'summary':summary,'captures':rows,'limitations':['Only the local hash-distinct PCAP index; not all possible historic captures. Strict extraction rejects incomplete streams; no resynchronization.','Correlation is per TCP endpoint pair and transaction ID; repeat IDs remain ambiguous. Initial boundary not independently proven.','Observed handle prefixes and successful configuration replies are not evidence of exclusive ownership or an available app allocation.','Resource type and variant describe transport; they do not prove visual pixels or independent display destination.','No network, writes, activation, or generated live protocol traffic.']}
    a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
