"""Produce LOCAL review/rollback files only. Never edits an input or vehicle.
The provider-owned timed dependency was rejected by native failure tests on
2026-12-07. Reproduction is explicit and for evidence only, never installation.
"""
import argparse,copy,difflib,hashlib,json,re
from pathlib import Path
import xml.etree.ElementTree as E
BASE='813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c'
def sha(b):return hashlib.sha256(b).hexdigest()
def entries(raw,tag):return list(re.finditer(r'   <'+tag+r'>.*?   </'+tag+r'>',raw,re.S))
def num(block):return int(E.fromstring(block).findtext('Number'))
def field(block,tag,text):
 pattern=r'<'+tag+r'(?:\s*/>|>.*?</'+tag+r'>)'
 result,n=re.subn(pattern,'<'+tag+'>'+text+'</'+tag+'>',block,count=1,flags=re.S);assert n==1;return result

def prepare(baseline,out,*,reproduce_rejected=False):
 if not reproduce_rejected:
  raise ValueError('Startup draft REJECTED: provider load failure leaves its timer unarmed; early exit removes monitoring. See V3-MOST-STARTUP-QUALIFICATION-2026-12-07.md. Use explicit research reproduction only.')
 raw=baseline.read_bytes();assert sha(raw)==BASE,'Unexpected retained baseline: refuse'
 text=raw.decode();root=E.fromstring(raw);inventory={}
 for tag in ('Process','Interface','Environment','Package'):
  ids=[int(x.findtext('Number')) for x in root.find(tag+'Table')];assert len(ids)==len(set(ids));inventory[tag]=ids
 iface=max(inventory['Interface'])+1;proc=max(inventory['Process'])+1;package=max(inventory['Package'])+1
 interface={num(m.group()):m.group() for m in entries(text,'Interface')}
 processes={num(m.group()):m.group() for m in entries(text,'Process')}
 packages={num(m.group()):m.group() for m in entries(text,'Package')}
 names=['/proc/mount/dev/name/local/supra-v3-capture-ready','/proc/mount/fs/ram5','veom0']
 new_interfaces=[]
 for i,name in enumerate(names):
  b=interface[59 if i==2 else 20]
  for key,value in [('Number',str(iface+i)),('Name',name),('AvailabilityTimeout','500'),('CheckInterval','50')]:b=field(b,key,value)
  new_interfaces.append(b)
 additions=[];candidate=text
 for i,old in enumerate((105,106,107)):
  b=processes[old]
  # Original process fields are byte-preserved except adding the new timed wait.
  if old==105:changed=field(b,'RequiresTimedInterface',str(iface))
  else:changed=b.replace('<RequiresTimedInterface>20</RequiresTimedInterface>','<RequiresTimedInterface>20</RequiresTimedInterface>\n      <RequiresTimedInterface>'+str(iface)+'</RequiresTimedInterface>')
  candidate=candidate.replace(b,changed,1)
  args='/opt/hmi/bin/supra-v3-passive-socketipc-qnx --capture veom0 /fs/ram5/supra-v3-socketipc /var/opt/sys/supra-v3-capture.armed'
  for key,value in [('Number',str(proc+i)),('Name','/opt/hmi/bin/supra-v3-early-recorder-qnx'),('Args',args),('ResArgs',args),('Prio','5')]:b=field(b,key,value)
  b=re.sub(r'      <RequiresInterface>.*?</RequiresInterface>\n','',b)
  b=b.replace('<ProvidesInterface />','<ProvidesInterface />\n      <RequiresInterface>36</RequiresInterface>')
  b=field(b,'ProvidesTimedInterface',str(iface))
  b=field(b,'RequiresTimedInterface',str(iface+1)).replace('</RequiresTimedInterface>','</RequiresTimedInterface>\n      <RequiresTimedInterface>'+str(iface+2)+'</RequiresTimedInterface>',1)
  additions.append(b)
 pkg=packages[62]
 for key,value in [('Number',str(package)),('Name','V3_CAPTURE_REVIEW_ONLY')]:pkg=field(pkg,key,value)
 for i,old in enumerate((105,106,107)):pkg=pkg.replace('<HostsProcess>'+str(old)+'</HostsProcess>','<HostsProcess>'+str(proc+i)+'</HostsProcess>')
 for tag,blocks in [('Interface',new_interfaces),('Process',additions),('Package',[pkg])]:
  candidate=candidate.replace('</'+tag+'Table>','\n'+'\n'.join(blocks)+'\n</'+tag+'Table>',1)
  candidate=field(candidate,tag+'Count',str(len(inventory[tag])+len(blocks)))
 result=candidate.encode();parsed=E.fromstring(result)
 # Compare every existing item; isolate exactly the permitted additions.
 for tag in inventory:
  original=list(root.find(tag+'Table'));new=list(parsed.find(tag+'Table'))
  for before,after in zip(original,new):
   expected=copy.deepcopy(before)
   if tag=='Process' and int(before.findtext('Number')) in (105,106,107):
    waits=expected.findall('RequiresTimedInterface')
    if waits[0].text is None:waits[0].text=str(iface)
    else:E.SubElement(expected,'RequiresTimedInterface').text=str(iface)
   def values(x):return sorted((c.tag,(c.text or '').strip(),E.tostring(c).split(b'>',1)[0]) for c in x)
   assert values(expected)==values(after),(tag,before.findtext('Number'))
 assert parsed.findtext('ProcessCount')==str(len(parsed.find('ProcessTable')))
 out.mkdir(parents=True,exist_ok=False)
 (out/'baseline-v1.cfg').write_bytes(raw);(out/'candidate-UNAPPLIED.cfg').write_bytes(result)
 (out/'configuration.diff').write_text(''.join(difflib.unified_diff(text.splitlines(True),candidate.splitlines(True),fromfile='retained-v1/starter.cfg',tofile='UNAPPLIED/starter.cfg')))
 manifest=dict(baseline_sha256=BASE,candidate_sha256=sha(result),inventory=inventory,
  allocated=dict(interfaces=list(range(iface,iface+3)),processes=list(range(proc,proc+3)),package=package),
  status='REJECTED RESEARCH REPRODUCTION; provider load failure or early exit can prevent the timed dependency from releasing MOST',
  installation_eligible=False,
  original_most_names_preserved=True,unrelated_entries_preserved=True,byte_exact_restore=True,
  baseline_is_fresh_vehicle_match=False,
  persists=['startup configuration additions until explicitly restored','two new executable files until removed','armed token and consumed marker until removed'],
  volatile=['RAM5 PCAP/sidecar/claim','process-owned QNX name attachment'],
  warning='No installation or connection procedure is generated.')
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 restore(out/'candidate-UNAPPLIED.cfg',out/'baseline-v1.cfg',out/'manifest.json',out/'restored-check.cfg')
 assert (out/'restored-check.cfg').read_bytes()==raw
 return manifest

def restore(current,baseline,manifest,out):
 m=json.loads(manifest.read_text());b=baseline.read_bytes()
 assert sha(current.read_bytes())==m['candidate_sha256'],'Unexpected candidate: refuse rollback'
 assert sha(b)==BASE==m['baseline_sha256'],'Unexpected saved baseline: refuse rollback'
 with out.open('xb') as f:f.write(b)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--reproduce-rejected-draft',action='store_true',help='Offline evidence reproduction only; not an installation candidate')
 a=p.parse_args()
 r=prepare(a.baseline,a.out,reproduce_rejected=a.reproduce_rejected_draft);print(json.dumps({k:v for k,v in r.items() if k!='inventory'}))
