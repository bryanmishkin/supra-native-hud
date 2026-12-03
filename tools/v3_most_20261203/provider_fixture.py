from runtime_fixture import setup
from unicorn.arm_const import *

def provider_setup(include_most=True):
 n=setup();registry=n.alloc(32);mux=n.alloc(0x100);entry=n.alloc(28);address=n.alloc(8)
 # Reconstruct the retained controller's exact MOST service entry (12c8b4..12c8e4).
 n.call(n.symbol('_ZN19CHBComponentAddressC1Eti'),[address,10,1])
 n.call(0x12bb44,[entry,0xec0231,address,1],[0,1,4,5,1,0])
 n.call(n.symbol('_ZN20CHBComponentRegistryC1EPKNS_8CHBEntryEi'),[registry,entry,int(include_most)])
 n.call(n.symbol('_ZN11CHBProxyMuxC1ERK20CHBComponentRegistryPKN13HBApplication12SHBDSIConfigE'),[mux,registry,0])
 n.call(n.symbol('_ZN11CHBProxyMux10setCurrentERS_'),[mux])
 n.word(0x130d9db0+0xc,3)
 dispatcher=n.alloc(0x200);manager=n.alloc(0x40);server=n.alloc(0x40)
 n.call(n.symbol('_ZN13CHBDispatcherC1Ev'),[dispatcher])
 n.call(n.symbol('_ZN15CHBTimerManagerC1ER13CHBDispatcherRN7HBTimer14SHBTimerServerE'),[manager,dispatcher,server])
 n.call(n.symbol('_ZN15CHBTimerManager10setCurrentEPS_'),[manager])
 return n
