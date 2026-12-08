"""Static native-settings ABI gate; does not load the plugin or contact the car."""
import argparse,hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from audit_target import inspect,audit

def audit_settings(binary,runtime):
 framework=runtime/'libAppFramework.A.so'
 sha=hashlib.sha256(framework.read_bytes()).hexdigest()
 assert sha=='ef2488b007d592301d8f21d9aa60771ad552d06b5e97c29e7813e3946644d820','Unreviewed framework'
 candidate=inspect(binary);closure=audit(binary,runtime)
 assert not closure['missing_libraries'],closure['missing_libraries']
 missing=closure['unresolved_strong_symbols'];assert not missing,missing
 assert candidate['machine']=='EM_ARM' and candidate['bits']==32 and candidate['type']=='ET_DYN' and 'pluginAppInfo' in candidate['exports']
 bindings=[]
 with framework.open('rb') as stream:
  e=ELFFile(stream);vt=next(s for s in e.get_section_by_name('.dynsym').iter_symbols() if s.name=='_ZTVN3bmw9PluginAppE')
  assert vt['st_size']==172,'Prototype must copy exactly the reviewed43-word table'
  for section in e.iter_sections():
   if section['sh_type'] not in ('SHT_REL','SHT_RELA'):continue
   for rel in section.iter_relocations():
    for slot in (22,23):
     if rel['r_offset']==vt['st_value']+(slot+2)*4:
      bindings.append(dict(slot=slot,symbol=e.get_section(section['sh_link']).get_symbol(rel['r_info_sym']).name))
 assert {'slot':22,'symbol':'_ZN3bmw9PluginApp6onInitEv'} in bindings
 assert {'slot':23,'symbol':'_ZN3bmw9PluginApp10onFinalizeEv'} in bindings
 report=dict(candidate=candidate,framework_sha256=sha,vtable_words=43,framework_vtable=bindings,unresolved_strong_symbols=missing,static_gate_passed=True,loaded_in_native_hmi=False,limits='Static import/vtable check only. Native HMI loading, XML admission, focus callbacks and physical controller operation remain unverified.')
 return report

if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("binary","runtime","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();report=audit_settings(a.binary,a.runtime)
 a.output.write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!="candidate"}))
