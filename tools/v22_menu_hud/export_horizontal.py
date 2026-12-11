"""Export receiver evidence without repainting HUD pixels. Retain full originals."""
import argparse,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw

p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('destination',type=Path);p.add_argument('--hmi-run',required=True);a=p.parse_args()
d=a.evidence/'combined';out=a.destination;out.mkdir(parents=True,exist_ok=False)
analysis=json.loads((d/'analysis.json').read_text());assert analysis['passed']
stages=json.loads((d/'stages.json').read_text());bylabel={s['label']:s for s in stages}
samples=[json.loads(s) for s in (d/'display-samples.jsonl').read_text().splitlines()]
box=(207,55,437,91)
for name in ('horizontal-selected','horizontal-restored-flash','horizontal-final-withdrawal'):
    for display in ('hud','cluster'):shutil.copyfile(d/f'{name}-{display}.png',out/f'{name}-{display}.png')
reopened='horizontal-reopened-confirmed' if analysis['native_navigation_assisted'] else 'horizontal-reopened'
for name in ('horizontal-selected','horizontal-view-settings','horizontal-threshold-6700','horizontal-restored-off',reopened):
    shutil.copyfile(a.evidence/'cache/runs'/a.hmi_run/f'{name}.png',out/f'{name}-menu.png')
for name in ('horizontal-rpm-4250','horizontal-rpm-6000','horizontal-rpm-6500','horizontal-restored-flash'):
    im=Image.open(d/f'{name}-hud.png').convert('RGB').crop(box);im.save(out/f'{name}-230x36.png')
    im.resize((690,108),Image.Resampling.NEAREST).save(out/f'{name}-3x.png')
# Captured gear sequence. Captions occupy new pixels outside the native region.
names=('N','R','1','2','3','4','5','6','unavailable')
sheet=Image.new('RGB',(750,9*120),(18,18,18));draw=ImageDraw.Draw(sheet)
for i,name in enumerate(names):
    im=Image.open(d/f'horizontal-gear-{name}-hud.png').convert('RGB').crop(box)
    draw.text((8,i*120+8),name,fill='white');sheet.paste(im.resize((690,108),Image.Resampling.NEAREST),(55,i*120+6))
sheet.save(out/'native-gears-3x.png')
# Use successive scanout observations from the restored flashing stage. Playback
# illustrates the captured sequence; it is not a receiver refresh measurement.
stage=bylabel['horizontal-restored-flash'];selected=[]
for sample in samples:
    if stage['start_ns']+500_000_000<=sample['monotonic_ns']<=stage['end_ns'] and (not selected or sample['frame']!=selected[-1]['frame']):selected.append(sample)
assert len(selected)>=4
frames=[];durations=[]
for i,sample in enumerate(selected):
    im=Image.open(d/'frames'/f"{sample['frame']}.png").convert('RGB').crop(box).resize((690,108),Image.Resampling.NEAREST)
    pal=im.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
    assert pal.convert('RGB').tobytes()==im.tobytes(),'GIF conversion would change HUD colors'
    frames.append(pal)
    end=selected[i+1]['monotonic_ns'] if i+1<len(selected) else stage['end_ns']
    durations.append(max(20,round((end-sample['monotonic_ns'])/10_000_000)*10))
frames[0].save(out/'native-shift-cue-3x.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=False,disposal=2)
(out/'provenance.json').write_text(json.dumps(dict(source_run=a.hmi_run,source='Unchanged paired008 receiver PNG scanout and native QNX QMP screendumps',crop=list(box),enlargement='3x nearest neighbor; no repainting',gif_samples=selected,gif_durations_ms=durations,refresh_benchmark=False),indent=2)+'\n')
print(out)
