"""Create an isolated paired-emulator copy and verify protected image hashes."""
import argparse,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--experiment',type=Path,required=True);a=p.parse_args()
root=a.workspace.resolve();target=a.experiment.resolve();source=root/'outputs/hud-full-emulator-008/supra-mid'
assert not target.exists(),target
target.mkdir(parents=True)
shutil.copytree(source,target/'work/supra-mid',ignore=shutil.ignore_patterns('run','out'))
checks=[]
for name in ('5ffb.bin','5ffc.bin','5ffd.bin','5ffe.bin','nor.bin','full.bin','k_image.bin','nand.img'):
 def digest(p):
  with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 original=digest(source/name);assert digest(target/'work/supra-mid'/name)==original
 checks.append({'name':name,'sha256':original})
(target/'originals.json').write_text(json.dumps(checks,indent=2)+'\n')
shutil.copytree(Path(__file__).parent,target/'source',ignore=shutil.ignore_patterns('__pycache__'))
print(target)
