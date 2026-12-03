"""Offline native constructor/create probe; all runtime fixtures recorded."""
import struct
from native_chb import Native
from unicorn.arm_const import *

def setup(primary='controller',extra_images=()):
 n=Native(primary=primary,extra_images=extra_images);cpu_flags=n.w(0x1402fd04+8+n.w(0x1402fd58)+n.w(0x1402fd5c));n.word(cpu_flags,2);tls=n.alloc(0x1000);os_tls=n.alloc(0x1000)
 n.word(n.symbol('_ZN21CHBThreadLocalStorage8sNumKeysE'),16)
 n.word(n.symbol('_ZN20CHBMOSTConfigManager20smpMOSTConfigManagerE')+0xc,1)
 n.word(0x130da524+0xc,2)
 n.custom[n.symbol('pthread_getspecific')]=lambda n:n.ret(tls)
 n.custom[n.symbol('__tls')]=lambda n:n.ret(os_tls)
 n.custom[n.symbol('__get_errno_ptr')]=lambda n:n.ret(os_tls+0x40)
 def clock(n):
  if n.u.reg_read(UC_ARM_REG_R0):n.u.mem_write(n.u.reg_read(UC_ARM_REG_R0),struct.pack('<Q',1000000000))
  n.u.reg_write(UC_ARM_REG_R1,0);n.ret(1000000000)
 n.custom[n.symbol('_ZN17HBOperatingSystem16getMonotonicTimeEPy')]=clock
 for x in ['__cxa_atexit','pthread_mutex_lock','pthread_mutex_unlock','SyncTypeCreate_r','SyncTypeCreate']:
  n.custom[n.resolve(x)]=lambda n:n.ret()
 for name,addr in n.exports.items():
  if 'HBKernelTrace' in name:n.custom[addr]=lambda n:n.ret()
 n.call(0x1011a010)
 if primary=='controller':n.call(0xca57c4)
 n.call(0x1012f638) # recorded MOST .init_array entry, project config constructor
 return n
