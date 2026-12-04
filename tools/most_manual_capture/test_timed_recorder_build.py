#!/usr/bin/env python3
"""Focused offline timing-expression, static ABI and build-admission controls.

The compiled C probe contains the exact new arming block with clock/alarm stubs.
It is a host arithmetic/order check, not a QNX, BPF or real alarm execution test.
"""
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest import mock

import build_timed_recorder as build

KIT = Path(__file__).resolve().parent


class FocusedControls(unittest.TestCase):
    def test_exact_source_arm_block_preserves_shutdown_margin_and_guards(self):
        source = build.checked_file(KIT/'source'/build.SOURCE_NAME, build.SOURCE_SHA256).decode()
        original = build.checked_file(KIT/'source'/'passive_socketipc.c', build.ORIGINAL_SOURCE_SHA256).decode()
        comment = source.index(' /* Arm the requested deadline before claiming output.')
        begin = source.index(' t=mono();if(t<start||t-start>=seconds-1)', comment)
        end = source.index(' /* One prefix is one experiment.', begin)
        block = source[begin:end]
        self.assertLess(source.index('alarm(alarm_seconds)'), source.index('claim=exclusive'))
        self.assertEqual(source.count('t=mono();if(t<start||t-start>=seconds-1)'), 2)
        self.assertNotIn('alarm((unsigned int)(seconds-(t-start)))', source)
        self.assertIn('alarm((unsigned int)(seconds-(t-start)))', original)
        compiler = shutil.which('cc')
        self.assertIsNotNone(compiler, 'Host C compiler needed for the exact-expression check')
        harness = r'''
#include <assert.h>
#include <stdio.h>
static double clock_value;
static unsigned int armed;
static double mono(void) { return clock_value; }
static unsigned int alarm(unsigned int seconds) { armed=seconds; return 0; }
static unsigned int request(unsigned long seconds, double elapsed) {
 double start=1200.0,t;
 const char *reason="initialization_error";
 clock_value=start+elapsed;armed=0;
ARM_BLOCK
done:
 (void)reason;
 return armed;
}
int main(void) {
 struct sample { unsigned long seconds; double elapsed; unsigned int expected; } cases[]={
  {2,0,2}, {2,0.002,2}, {2,0.999999,2}, {2,1,0},
  {15,0,15}, {15,0.002,15}, {15,0.999999,15}, {15,1,14},
  {15,13.999999,2}, {15,14,0}, {15,15,0}, {15,-0.01,0},
  {240,0,240}, {240,0.002,240}, {240,238.999999,2}, {240,239,0}
 };
 unsigned int i;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);++i) {
  unsigned int n=request(cases[i].seconds,cases[i].elapsed);
  double end=cases[i].elapsed+n;
  assert(n==cases[i].expected);
  if(n) {
   assert(end+1e-8>=cases[i].seconds);
   assert(end<cases[i].seconds+1.0+1e-8);
   assert(end-(cases[i].seconds-1.0)+1e-8>=1.0);
  }
 }
 /* The original floor conversion is an explicit contrasting control. */
 assert(0.002+(unsigned int)(15.0-0.002)-14.0<0.003);
 puts("PASS: 16 boundary cases; requested deadline and >=1s intended cleanup margin; old floor counterexample reproduced");
 return 0;
}
'''.replace('ARM_BLOCK', block)
        with tempfile.TemporaryDirectory(prefix='supra-timing-unit-') as directory:
            path = Path(directory)
            (path/'probe.c').write_text(harness)
            compiled = subprocess.run([compiler, '-std=c99', '-Wall', '-Wextra', '-Werror', '-O2',
                                       str(path/'probe.c'), '-o', str(path/'probe')],
                                      capture_output=True, timeout=30)
            self.assertEqual(compiled.returncode, 0, compiled.stderr.decode())
            result = subprocess.run([str(path/'probe')], capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertIn(b'16 boundary cases', result.stdout)

    def test_abi_baseline_and_contrasting_machine_dependency_attribute(self):
        original = build.checked_file(KIT/'target'/'passive_socketipc-qnx', build.ORIGINAL_BINARY_SHA256)
        report = build.checked_file(KIT/'provenance'/'passive_socketipc-qnx.readelf',
                                    build.ORIGINAL_READELF_SHA256).decode()
        self.assertTrue(build.check_abi(original, original, report, report)['passed'])
        changed = bytearray(original)
        struct.pack_into('<H', changed, 18, 3)
        self.assertFalse(build.check_abi(changed, original, report, report)['passed'])
        self.assertFalse(build.check_abi(original, original,
            report.replace('Shared library: [libsocket.so.3]', 'Shared library: [different.so]'),
            report)['passed'])
        self.assertFalse(build.check_abi(original, original,
            report.replace('Tag_CPU_arch: v7', 'Tag_CPU_arch: v6'), report)['passed'])

    def test_build_refuses_existing_output_missing_docker_and_wrong_image(self):
        with tempfile.TemporaryDirectory(prefix='supra-build-guards-') as directory:
            kit = Path(directory)
            (kit/'prepared').mkdir()
            with mock.patch.object(build.subprocess, 'run') as call:
                with self.assertRaisesRegex(ValueError, 'already exists'):
                    build.build(kit)
                call.assert_not_called()
            (kit/'prepared').rmdir()
            for relative in ('source/'+build.SOURCE_NAME, 'source/passive_socketipc.c',
                             'target/passive_socketipc-qnx', 'provenance/passive_socketipc-qnx.readelf',
                             'LIBPCAP-NOTICE.txt'):
                destination = kit/relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((KIT/relative).read_bytes())
            with mock.patch.object(build.shutil, 'which', return_value=None), \
                    mock.patch.object(build.subprocess, 'run') as call:
                with self.assertRaisesRegex(RuntimeError, 'Docker is unavailable'):
                    build.build(kit)
                call.assert_not_called()
            self.assertFalse((kit/'prepared').exists())
            wrong = subprocess.CompletedProcess([], 0, b'sha256:'+b'0'*64+b'\n', b'')
            with mock.patch.object(build.shutil, 'which', return_value='/mock/docker'), \
                    mock.patch.object(build.subprocess, 'run', return_value=wrong) as call:
                with self.assertRaisesRegex(ValueError, 'image ID differs'):
                    build.build(kit)
                self.assertEqual(call.call_count, 1)
                self.assertEqual(call.call_args.args[0][1:3], ['image', 'inspect'])
            self.assertFalse((kit/'prepared').exists())


if __name__ == '__main__':
    unittest.main()
