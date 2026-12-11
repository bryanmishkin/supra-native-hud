#!/usr/bin/env python3
"""Presentation of newly code-rendered 230x36 comparisons; no image retouching."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw', type=Path)
    p.add_argument('out', type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    font = lambda size: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', size)
    images = {}
    for path in sorted(a.raw.glob('*.bgra')):
        raw = path.read_bytes()
        assert len(raw) == 230*36*4
        images[path.stem] = Image.frombytes('RGBA', (230, 36), raw, 'raw', 'BGRA').convert('RGB')
    for rpm in (4250, 6000, 6500):
        for kind in ('ramp', 'bar'):
            images[f'static-{rpm}-{kind}'].save(a.out / f'{kind}-{rpm}-230x36.png')
    # Actual 1x pixel area; all text/borders sit outside the two HUD canvases.
    native = Image.new('RGB', (508, 102), '#171b20')
    d = ImageDraw.Draw(native)
    for x, kind, label in ((16, 'ramp', 'Current Ramp + gear'), (262, 'bar', 'Horizontal bar + gear')):
        d.text((x, 10), label, font=font(14), fill='#f4f6f8')
        d.rectangle((x-1, 33, x+230, 70), outline='#465260')
        native.paste(images[f'static-6500-{kind}'], (x, 34))
    d.text((16, 81), '230 x 36 each | Gear 3 | 6,500 RPM | cue on', font=font(12), fill='#bac3cd')
    native.save(a.out / 'native-size-comparison.png')
    # Pixel-faithful integer enlargement, with no smoothing or invented pixels.
    sheet = Image.new('RGB', (1468, 644), '#171b20')
    d = ImageDraw.Draw(sheet)
    d.text((28, 18), 'Same space. Same gear. Same shift cue.', font=font(28), fill='#ffffff')
    d.text((28, 57), 'Exact 230 x 36 source images, enlarged 3x without smoothing', font=font(17), fill='#aebbc9')
    for x, name, detail in ((28, 'CURRENT  /  RAMP + GEAR', 'Existing renderer, unchanged'),
                            (750, 'CONCEPT  /  HORIZONTAL BAR + GEAR', 'Continuous fill with 1,000-RPM marks')):
        d.text((x, 104), name, font=font(20), fill='#f3f6fa')
        d.text((x, 134), detail, font=font(16), fill='#aebbc9')
    for row, rpm in enumerate((4250, 6000, 6500)):
        y = 190 + row*148
        label = f'{rpm:,} RPM  |  Gear 3  |  '+('shift cue ON' if rpm == 6500 else 'shift cue off')
        for x, kind in ((28, 'ramp'), (750, 'bar')):
            d.text((x, y-26), label, font=font(16), fill='#d7dfe8')
            d.rectangle((x-1, y-1, x+690, y+108), outline='#465260')
            sheet.paste(images[f'static-{rpm}-{kind}'].resize((690, 108), Image.Resampling.NEAREST), (x, y))
    d.text((28, 610), 'Simulated inputs | 7,000-RPM scale | 6,500-RPM shift point | code-rendered mockups, not an emulator capture', font=font(16), fill='#aebbc9')
    sheet.save(a.out / 'comparison-3x.png')
    frames = []
    for i in range(200):
        canvas = Image.new('RGB', (1000, 154), '#171b20')
        d = ImageDraw.Draw(canvas)
        for x, kind, label in ((20, 'ramp', 'CURRENT / RAMP + GEAR'), (520, 'bar', 'CONCEPT / HORIZONTAL BAR + GEAR')):
            d.text((x, 12), label, font=font(17), fill='white')
            canvas.paste(images[f'motion-{i:03d}-{kind}'].resize((460, 72), Image.Resampling.NEAREST), (x, 45))
        d.text((20, 130), 'Simulated RPM sweep in gear 3 | identical cue timing | 2x pixels | not a refresh-rate measurement', font=font(14), fill='#bac3cd')
        frames.append(canvas)
    frames[0].save(a.out / 'comparison-motion.gif', save_all=True, append_images=frames[1:],
                   duration=[20 if i % 2 == 0 else 30 for i in range(200)], loop=0, disposal=2)
    provenance = dict(scope='Code-rendered mockups with simulated values, not a receiver/emulator capture.',
                      native_size=[230,36], gear=3, tach_max_rpm=7000, shift_rpm=6500,
                      preserved='Exact existing gear artwork and 10x10 cue at x110,y3; same colors, warning zones and cue semantics.',
                      difference='Replace rising segmented tach with continuous 184x10 fill at x40,y21 and eight sparse marks, including endpoints.',
                      enlargement='Integer nearest-neighbor only; presentation labels are outside each HUD image.',
                      animation='Illustrative 5-second cycle; GIF timing/quantization is not physical display timing.',
                      raw_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(a.raw.glob('*.bgra'))})
    (a.out / 'provenance.json').write_text(json.dumps(provenance, indent=2)+'\n')
    print('Wrote exact-size PNGs, comparison sheet and synchronized animation:', a.out)


if __name__ == '__main__':
    main()
