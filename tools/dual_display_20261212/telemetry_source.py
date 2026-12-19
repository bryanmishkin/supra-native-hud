#!/usr/bin/env python3
"""Independent, bounded simulated RPM publisher for host receiver tests only."""
import argparse,json,time
from pathlib import Path

def publish(path, log, stop, seconds, period):
    begin=time.monotonic();index=0;previous=None;maximum_gap=0
    with log.open('x') as stream:
        while not stop.exists() and time.monotonic()-begin < seconds:
            stamp=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
            rpm=6300 if (index//5)%2==0 else 6600
            temporary=path.with_name(path.name+'.new')
            temporary.write_text(f'{rpm} {stamp}\n');temporary.replace(path)
            published=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000
            row=dict(index=index,rpm=rpm,at_ms=stamp,published_ms=published)
            stream.write(json.dumps(row)+'\n');stream.flush()
            progress=path.with_name(path.name+'.index.new')
            progress.write_text(str(index));progress.replace(path.with_name(path.name+'.index'))
            if previous is not None:maximum_gap=max(maximum_gap,stamp-previous)
            previous=stamp;index+=1
            time.sleep(period)
    return dict(samples=index,maximum_sample_gap_ms=maximum_gap,stop_observed=stop.exists(),
                bounded_seconds=seconds,period_seconds=period,simulation=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('path','log','stop','result'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--seconds',type=float,default=900);p.add_argument('--period',type=float,default=.1)
    a=p.parse_args();assert 0<a.seconds<=900 and .01<=a.period<=1
    assert not a.path.exists() and not a.log.exists() and not a.result.exists() and not a.stop.exists()
    result=publish(a.path,a.log,a.stop,a.seconds,a.period)
    a.result.write_text(json.dumps(result,indent=2)+'\n')
