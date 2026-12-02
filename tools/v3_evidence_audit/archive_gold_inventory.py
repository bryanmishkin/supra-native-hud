#!/usr/bin/env python3
import sys,json,hashlib,zipfile,subprocess,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_saved_capture_coverage import packet_audit
root=Path(sys.argv[1]);out=Path(sys.argv[2]);loose=json.loads((out/'capture-inventory.json').read_text())['captures']; arcs=[];new={};errors=[]
for n in subprocess.check_output(['rg','--files','outputs','work'],cwd=root,text=True).splitlines():
 if not n.endswith('.zip'):continue
 try:
  with zipfile.ZipFile(root/n)as z:
   ms=[m for m in z.infolist()if m.filename.endswith(('.pcap','.pcapng'))];arcs.append({'path':n,'members':len(ms)})
   for m in ms:
    if m.file_size>64*1024*1024:errors.append({'path':n+'!'+m.filename,'error':'over 64MiB'});continue
    raw=z.read(m);h=hashlib.sha256(raw).hexdigest()
    if h in loose:continue
    if h in new:new[h]['sources'].append(n+'!'+m.filename);continue
    row={'sources':[n+'!'+m.filename],'bytes':len(raw)}
    try:row.update(packet_audit(raw))
    except Exception as e:row['excluded_reason']=str(e)
    new[h]=row
 except Exception as e:errors.append({'path':n,'error':str(e)})
gold=root/'outputs/Supra-HUD-v1-Gold-Master-2026-11-17';checks=[]
for line in(gold/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);p=gold/n;checks.append({'path':n,'match':p.is_file()and hashlib.sha256(p.read_bytes()).hexdigest()==h})
r={'zip_files_examined':len(arcs),'pcap_members':sum(a['members']for a in arcs),'archives':arcs,'archive_only_pcaps':new,'archive_errors':errors,'gold_manifest_files':len(checks),'gold_failures':[x for x in checks if not x['match']]};(out/'archive-gold-inventory.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k not in ['archives','archive_only_pcaps','archive_errors']}));print('archive only',len(new),'errors',len(errors))
