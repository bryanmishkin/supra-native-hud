"""Isolated emulator peripheral proxy. Never connects to vehicle interfaces.

Only the function processor writes the original input. Only this mediator writes
the graphics processor's proxy input; replies use a shared file unchanged.
"""
import argparse, importlib.util, json, os, selectors, time, signal
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--proxy',type=Path,required=True)
    p.add_argument('--parent',type=int,required=True)
    p.add_argument('--config',type=Path,required=True)
    a=p.parse_args();config=json.loads(a.config.read_text())
    original,proxy=str(a.original),str(a.proxy)
    spec=importlib.util.spec_from_file_location('link_transform',config['module'])
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    transform=module.make_transformer(config)
    input_path=Path(original+'.in');deadline=time.monotonic()+10
    while not input_path.exists():
        if time.monotonic()>deadline:raise TimeoutError('Emulator link input absent')
        time.sleep(.01)
    wake_in=os.open(original+'.kw',os.O_RDWR|os.O_NONBLOCK)
    wake_out=os.open(proxy+'.kw',os.O_RDWR|os.O_NONBLOCK)
    select=selectors.DefaultSelector();select.register(wake_in,selectors.EVENT_READ)
    count=0;pending=b'';errors=[];stop_requested=False;drain_deadline=None;last_data=time.monotonic()
    def request_stop(signum,frame):
        nonlocal stop_requested
        stop_requested=True
    signal.signal(signal.SIGTERM,request_stop)
    signal.signal(signal.SIGINT,request_stop)
    try:
        with input_path.open('rb',buffering=0) as source,Path(proxy+'.in').open('ab',buffering=0) as target:
            while True:
                try:os.kill(a.parent,0)
                except ProcessLookupError:stop_requested=True
                if Path(proxy+'.stop').exists():stop_requested=True
                if stop_requested and drain_deadline is None:
                    last_data=time.monotonic()
                    drain_deadline=last_data+.25
                data=source.read(65536)
                if data:
                    last_data=time.monotonic()
                    pending+=data
                    while b'\n' in pending:
                        raw,pending=pending.split(b'\n',1)
                        line=raw.decode('ascii')+'\n'
                        if config.get('arm_file') and Path(config['arm_file']).exists():
                            transform.after_seconds=0
                        output=transform.process_line(line)
                        assert output.endswith('\n') and output.count('\n')==1
                        target.write(output.encode('ascii'));count+=1
                    try:os.write(wake_out,b'p')
                    except BlockingIOError:pass
                else:
                    if drain_deadline is not None and (time.monotonic()>=drain_deadline or time.monotonic()-last_data>=.05):break
                    for _,_ in select.select(.001):
                        try:
                            while os.read(wake_in,4096):pass
                        except BlockingIOError:pass
    except BaseException as e:
        errors.append(repr(e));raise
    finally:
        Path(proxy+'.report.json').write_text(json.dumps(dict(lines=count,pending_bytes=len(pending),errors=errors,transform=transform.report(),scope='Isolated emulated interprocessor peripheral mediation, not a head-unit service or vehicle deployment interface'),indent=2)+'\n')
        select.close();os.close(wake_in);os.close(wake_out)

if __name__=='__main__':main()
