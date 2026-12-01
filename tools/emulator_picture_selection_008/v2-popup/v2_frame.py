"""V2 native popup text: no pressure source is inferred from unavailable data."""
import math

def frame_text(rpm, age_seconds, simulated=False):
    valid=(isinstance(rpm,(float,int)) and not isinstance(rpm,bool)
           and math.isfinite(rpm) and 0<=rpm<=9000
           and isinstance(age_seconds,(float,int)) and math.isfinite(age_seconds)
           and 0<=age_seconds<=0.5)
    title='SHIFT' if valid and rpm>=6500 else 'PERF V2'
    if simulated:title+=' / SIM'
    value=f'{int(rpm):,}' if valid else '--'
    return [title, 'RPM '+value, 'BOOST -- PSI']
