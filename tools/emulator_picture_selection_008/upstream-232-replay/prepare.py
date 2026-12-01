from pathlib import Path
import subprocess,json,hashlib
p=Path(__file__).resolve().parent;repo=Path('work/g30-pip-reference');ref='84db9f8146d74e2da2f3a016699da65b4b9af92e';src=p/'upstream';src.mkdir(exist_ok=True)
def read(name):return subprocess.check_output(['git','-C',str(repo),'show',ref+':milestone-7/src/'+name]).decode()
names=['cluster/j29_graph_template.hpp','cluster/video/native/wire.hpp','cluster/video/native/presentation.hpp','cluster/profiles/g30.hpp','cluster/profiles/video.hpp','cluster/video/native/native_methods.inc']
manifest={}
for name in names:
 s=read(name);f=src/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s);manifest[name]=hashlib.sha256(s.encode()).hexdigest()
s=read(names[-1]);frag=s[s.index('unsigned create_string('):s.index('bool sink_ready(')]
(src/'producer.inc').write_text(frag)
(p/'emit.cpp').write_text('''#include <cstdio>
#include <cstring>
#include "cluster/j29_graph_template.hpp"
#include "cluster/video/native/presentation.hpp"
#include "cluster/profiles/video.hpp"
using namespace kombi::pip::detail;
using nbt::cluster::VideoProfile;
struct Emitter {
 bool guidance_call(int,unsigned method,const uint8_t* b,unsigned size,unsigned session,uint32_t* handle=0) {
  printf("WIRE %u ",method);for(unsigned i=0;i<size;++i)printf("%02x",b[i]);puts("");if(handle)*handle=200;return true;
 }
 void refresh(){}
 #include "producer.inc"
};
int main(){Emitter e;uint32_t handle=200;unsigned session=1;NativePipResource r={800,480,0,1};
 if(!e.guidance_start(0,handle,session,r))return 2;
 for(unsigned i=0;i<nbt::kombinav::tmpl::cancel_count;++i){const auto& f=nbt::kombinav::tmpl::cancel[i];printf("CANCEL %u ",f.method);for(unsigned j=0;j<f.len;++j)printf("%02x",f.body[j]);puts("");}
}
''')
subprocess.run(['c++','-std=c++11','-I'+str(src),str(p/'emit.cpp'),'-o',str(p/'emit')],check=True)
out=subprocess.check_output([str(p/'emit')]).decode();(p/'emitted.txt').write_text(out)
frames=[];cancel=[]
for line in out.splitlines():
 if line.startswith(('WIRE ','CANCEL ')):
  tag,m,h=line.split();(frames if tag=='WIRE' else cancel).append(dict(method=int(m),body=h))
assert len(frames)==100 and len(cancel)==6
(p/'producer-wire.json').write_text(json.dumps(dict(commit=ref,source_sha256=manifest,frames=frames,cancel=cancel,limits='Actual upstream guidance_start and label clearing execute on host with RPC recorder/refresh substitution. Shared handle200; normal external session created separately in paired replay. Not native QNX player execution.'),indent=2))
print('Emitted',len(frames),'requests and',len(cancel),'withdrawals from pinned upstream source')
