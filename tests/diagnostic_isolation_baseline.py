"""Control: the same worker without isolation must expose the shared-send stall."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from diagnostic_isolation_worker import rows, wait, V22Server


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ('worker', 'profile', 'out'):
        p.add_argument('--' + k, type=lambda x: Path(x).resolve(), required=True)
    a = p.parse_args()
    root = Path(tempfile.mkdtemp(prefix='diag-baseline-'))
    (root / 'dsi').mkdir()
    control = root / 'control'
    control.write_text('normal\n')
    (root / 'style').write_text('1\n')
    server = V22Server('gears', root)
    server.start()
    env = {k: v for k, v in os.environ.items() if not k.startswith('SUPRA_')}
    env.update(SUPRA_TEST_DSI_DIR=str(root / 'dsi'), SUPRA_TEST_DSI_CONTROL=str(control),
               SUPRA_V23_STYLE_FILE=str(root / 'style'))
    proc = None
    try:
        with (root / 'stdout').open('wb') as so, (root / 'stderr').open('wb') as se:
            proc = subprocess.Popen([str(a.worker), '--parked-v2-wide-combined-candidate', str(a.profile),
                                     *(['127.0.0.1'] * 3), 'test-only', '15', str(root / 'journal')],
                                    env=env, stdout=so, stderr=se)
            wait(lambda: any(r.get('boost_visible') for r in rows(root / 'journal')))
            control.write_text('block-diagnostic\n')
            log = root / 'dsi' / (str(proc.pid) + '.jsonl')
            wait(lambda: any(r.get('mode') == 'block-diagnostic' for r in rows(log)))
            proc.wait(timeout=3)
        result = rows(root / 'stdout')[-1]
        assert proc.returncode == 2 and result['reason'] == 'rpm_transport:factory feed stale', result
        assert result['cleanup_verified'] and not server.resources and not server.errors
        assert len(list((root / 'dsi').glob('*.jsonl'))) == 1 and server.connections == 0
        (root / 'summary.json').write_text(json.dumps(dict(shared_send_stall_reproduced=True,
                                            actual_worker_result=result), indent=2) + '\n')
        print('Non-isolated control: blocked diagnostic send causes RPM stale exit; cleanup verified')
    finally:
        if proc and proc.poll() is None:
            proc.kill(); proc.wait()
        server.close()
        shutil.copytree(root, a.out, ignore=shutil.ignore_patterns('*.handoff'))
        shutil.rmtree(root)


if __name__ == '__main__':
    main()
