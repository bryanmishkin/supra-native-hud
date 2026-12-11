#!/usr/bin/env python3
"""Re-encode native decoded reply observations for the production feed callbacks.

No network or vehicle I/O. This bridge deliberately does not claim automatic
native DSI transport delivery; it verifies the app's handling of observed fan-out.
"""
import argparse,hashlib,json,struct,subprocess
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--native',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
 a=p.parse_args();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False)
 report=json.loads(a.native.read_text());assert report['passed']
 header=['struct NativeClient {unsigned id,address,context;};','static const NativeClient nativeClients[]={']
 for c in report['clients']:header.append('{%d,%d,%d},'%(c['client_id'],c['logical_address'],c['context']))
 header+=['};','struct NativeRecord {unsigned context;const unsigned char* bytes;unsigned size;};']
 rows=[]
 for group in report['corpus']:
  for e in group['events']:
   m=e['message'];body=bytes.fromhex(m['body'])
   b=struct.pack('<IIIHHBBHB3xII',m['transmission'],m['variant'],m['control'],m['destination'],m['source'],m['fblock'],m['instance'],m['function'],m['operation'],m['client_id'],len(body))+body
   label='nativeBytes%d'%len(rows);header.append('static const unsigned char %s[]={%s};'%(label,','.join(str(x) for x in b)))
   rows.append('{%d,%s,sizeof(%s)},'%(e['context'],label,label))
 header+=['static const NativeRecord nativeRecords[]={']+rows+['};','static const unsigned nativeRecordCount=sizeof(nativeRecords)/sizeof(nativeRecords[0]);']
 (a.out/'native_optional_corpus.hpp').write_text('\n'.join(header)+'\n')
 repo=Path(__file__).resolve().parents[1]
 command=['c++','-std=gnu++98','-Wall','-Wextra','-Werror','-pthread','-Isrc','-Ivendor/nbt/src','-I'+str(a.out),'-DSUPRA_V22','-DSUPRA_FACTORY_RPM_FAST','-DSUPRA_FACTORY_RPM_POLL_MS=10','-DSUPRA_FACTORY_DIAGNOSTICS','-DSUPRA_DIAGNOSTIC_ISOLATION','tests/test_native_optional_replies.cpp','-o',str(a.out/'replies')]
 (a.out/'command.json').write_text(json.dumps(command,indent=2)+'\n')
 for name,cmd in [('build',command),('run',[str(a.out/'replies')])]:
  result=subprocess.run(cmd,cwd=repo,capture_output=True,timeout=60)
  (a.out/(name+'.stdout')).write_bytes(result.stdout);(a.out/(name+'.stderr')).write_bytes(result.stderr)
  result.check_returncode()
 verification=dict(passed=True,native_report_sha256=hashlib.sha256(a.native.read_bytes()).hexdigest(),records=len(rows),
  scope=__doc__,sources={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [repo/'tests/test_native_optional_replies.cpp',repo/'src/factory_rpm.cpp',Path(__file__)]})
 (a.out/'verification.json').write_text(json.dumps(verification,indent=2)+'\n');print(json.dumps(verification))
if __name__=='__main__':main()
