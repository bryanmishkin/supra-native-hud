"""Publish sampled native screenshots, never expected/input frames, as a GIF."""
import argparse, hashlib, json, shutil
from pathlib import Path
from PIL import Image

def make(run, output):
    scene = run / 'scene'
    acceptance = json.loads((scene / 'acceptance.json').read_text())
    assert acceptance['passed'] and acceptance['unique_full_crop_matches'] == 24
    rows = json.loads((scene / 'external-observations.json').read_text())
    selected = [next(r for r in rows if r['frame'] == i) for i in range(24)]
    assert all(a['monotonic'] < b['monotonic'] for a, b in zip(selected, selected[1:]))
    output.mkdir(exist_ok=False)
    frames, durations, sources = [], [], []
    for i, row in enumerate(selected):
        path = scene / (row['label'] + '-hud.png')
        frames.append(Image.open(path).convert('RGB'))
        elapsed = selected[i+1]['monotonic'] - row['monotonic'] if i+1 < len(selected) else .6
        durations.append(max(10, round(elapsed * 1000 / 10) * 10))
        sources.append(dict(frame=row['frame'], source=str(path.resolve()),
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            captured_monotonic=row['monotonic'], gif_duration_ms=durations[-1]))
    frames.append(Image.open(scene / 'cleared-hud.png').convert('RGB'))
    durations.append(2000)
    frames[0].save(output / 'external-dashboard.gif', save_all=True,
                   append_images=frames[1:], duration=durations, loop=0, disposal=2)
    shutil.copyfile(scene / (selected[-1]['label'] + '-hud.png'), output / 'dashboard-hud.png')
    shutil.copyfile(scene / 'cleared-hud.png', output / 'cleared-hud.png')
    (output / 'sequence.json').write_text(json.dumps(dict(
        scope='Actual native HUD PNG samples, original dimensions and brightness. GIF palette is presentation only; acceptance uses full RGB PNGs.',
        sources=sources, cleanup_source=str((scene / 'cleared-hud.png').resolve()),
        limits='First observation of each distinct frame, not a continuous camera recording or refresh-rate benchmark.'), indent=2)+'\n')

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();make(a.run.resolve(),a.output.resolve())
