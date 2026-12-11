#!/usr/bin/env python3
"""Bounded offline execution of pinned factory property/subscription functions.

Requires a privately retained HmiMain3D and pyelftools/unicorn. No target I/O.
Framework, timer, stream and transport boundaries are explicit fixtures; the
property decision logic and sport-device initialization execute original ARM.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
    UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC,
)

SHA = 'fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'
OBJ, OWNER, MANAGER, FRAMEWORK = 0x10000000, 0x10010000, 0x10020000, 0x10021000
VT, STUB, STACK, END = 0x10030000, 0x10031000, 0x10040000, 0x10050000
REGS = (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3)


class Lab:
    def __init__(self, path):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
        self.u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        self.symbols = {}
        with path.open('rb') as f:
            elf = ELFFile(f)
            for seg in elf.iter_segments():
                if seg['p_type'] != 'PT_LOAD':
                    continue
                lo = seg['p_vaddr'] & ~4095
                hi = (seg['p_vaddr'] + seg['p_memsz'] + 4095) & ~4095
                self.u.mem_map(lo, hi-lo)
                self.u.mem_write(seg['p_vaddr'], seg.data())
            # Resolve defined-symbol relocations only. Unexpected external calls
            # stop below, rather than silently inheriting the host's libraries.
            for section in elf.iter_sections():
                if section['sh_type'] not in ('SHT_REL', 'SHT_RELA'):
                    continue
                table = elf.get_section(section['sh_link'])
                for rel in section.iter_relocations():
                    sym = table.get_symbol(rel['r_info_sym'])
                    if sym['st_value'] and rel['r_info_type'] in (21, 22):
                        self.w32(rel['r_offset'], sym['st_value'])
            for sym in elf.get_section_by_name('.dynsym').iter_symbols():
                self.symbols[sym.name] = (sym['st_value'], sym['st_size'])
            plt = elf.get_section_by_name('.plt')
            self.plt = (plt['sh_addr'], plt['sh_addr']+plt['sh_size'])
        self.u.mem_map(OBJ, 0x51000)
        self.u.hook_add(UC_HOOK_CODE, self.hook)
        self.reset()

    def w32(self, address, value):
        self.u.mem_write(address, struct.pack('<I', value))

    def r32(self, address):
        return struct.unpack('<I', self.u.mem_read(address, 4))[0]

    def reset(self, observers=1, comm=2, valid=False, timer=0):
        self.u.mem_write(OBJ, bytes(0x40000))
        self.events = []
        self.observers = observers
        self.functions = []
        self.list_address = None
        self.observe_native = False
        self.builder_native = False
        self.w32(OBJ, VT)
        self.w32(VT+0x30, 0x2192b7c)
        self.w32(VT+0x34, 0x21927dc)
        self.w32(VT+0x38, 0x2191a0c)  # Actual examined property vtable: NO-OP.
        self.w32(OBJ+0x10, OWNER)
        self.u.mem_write(OBJ+0x18, struct.pack('<H', 0xcd0))
        self.w32(OBJ+0x4c+0xc, OBJ)
        self.w32(OWNER+0x58, comm)
        self.u.mem_write(OBJ+0x60, bytes([valid]))
        self.w32(OBJ+0x64, timer)
        self.w32(OBJ+0x68, 16000)
        self.w32(MANAGER+8, MANAGER+0x100)
        self.w32(MANAGER+0x100, VT+0x100)
        self.w32(VT+0x100+0xc, STUB)
        self.w32(MANAGER+0x200, VT+0x200)
        self.w32(VT+0x200, STUB+4)
        self.w32(FRAMEWORK, VT+0x300)
        self.w32(VT+0x300+0xc, STUB+8)
        self.w32(VT+0x300+0x14, STUB+12)

    def ret(self, value=0):
        self.u.reg_write(UC_ARM_REG_R0, value)
        self.u.reg_write(UC_ARM_REG_PC, self.u.reg_read(UC_ARM_REG_LR))

    def hook(self, uc, address, size, unused):
        a = [uc.reg_read(r) for r in REGS]
        sp = uc.reg_read(UC_ARM_REG_SP)
        if address == END:
            uc.emu_stop()
        elif address == 0x219ef68:  # list constructor boundary
            self.list_address = a[0]
            self.functions = []
            self.ret()
        elif address == 0x211f90:  # native appendUInt16 call boundary
            assert a[0] == self.list_address
            self.functions.append(a[1])
            self.ret(1)
        elif address == 0x212314:
            self.ret(OWNER)
        elif address == 0x251518:
            self.ret(MANAGER)
        elif address == STUB:
            self.ret(MANAGER+0x200)
        elif address == STUB+4:
            self.events.append(dict(event='timer_update', handle=a[1], interval=a[2]))
            self.ret(1)
        elif address == STUB+8:
            self.ret(0x205e)
        elif address == STUB+12:
            self.events.append(dict(event='service_lookup', fblock=a[1], instance=a[2], address=a[3]))
            self.ret(OWNER)
        elif address == 0x2192734:
            self.events.append(dict(event='timer_create', interval=self.r32(sp), callback=hex(a[2])))
            self.ret(0x42)
        elif address == 0x2192f9c:
            self.events.append(dict(event='timer_cancel', handle=self.r32(self.r32(sp))))
            self.ret(1)
        elif address == 0x219ff34:
            self.ret(FRAMEWORK)
        elif address == 0x2180f44 and not self.builder_native:
            self.events.append(dict(event='notification_request', property_object=hex(a[0]-OWNER),
                                    control=a[1], client_address=hex(a[2]), functions=list(self.functions)))
            self.ret(1)
        elif address == 0x2191ff4:
            self.ret(self.observers)
        elif address == 0x21915c4:
            self.events.append(dict(event='property_error', reason=a[1]))
            self.ret(0)
        elif address == 0x2477e80:
            self.ret(OWNER)
        elif address == 0x2192434 and not self.observe_native:
            self.events.append(dict(event='observer_registration', offset=hex(a[0]-OWNER), callback=hex(a[3])))
            self.ret(1)
        elif address == 0x210208:
            self.events.append(dict(event='delegate_add', callback=hex(a[3])))
            self.observers += 1
            self.ret()
        elif address == 0x21989f4:
            self.events.append(dict(event='cached_value_delivered', property=hex(self.r32(sp))))
            self.ret()
        elif address == 0x20fc80:
            self.ret(OBJ+0x48)
        elif address == 0x212368:
            self.events.append(dict(event='sport_timer_timing', first=a[1], second=a[2]))
            self.ret()
        elif address == 0x21930d0:
            self.events.append(dict(event='stub_property_dirty', value=a[1]))
            self.ret()
        elif address == 0x24d18a0:
            value=struct.unpack('<H',self.u.mem_read(a[0]+0x28,2))[0]
            self.events.append(dict(event='sport_control_send_boundary',offset=hex(a[0]-OWNER),value=value,argument1=a[1],destination=hex(a[2])))
            self.ret(1)
        elif address in (0x25b544, 0x2122cc, 0x20ed38):
            self.ret()
        elif address == 0x20f260:
            self.w32(a[0], MANAGER+0x300)
            self.ret()
        elif address == STUB+16:  # empty diagnostic view of a supplied list
            self.u.mem_write(a[0]+12, bytes([0]))
            self.ret()
        elif address == 0x20ee04 and self.builder_native:
            # Empty debug-string view bypasses only trace formatting. The same
            # supplied list is passed to the final serialization boundary.
            self.ret()
        elif address == 0x2195a88 and self.builder_native:
            self.ret()
        elif address == 0x2191ab4 and self.builder_native:
            self.events.append(dict(event='message_header', operation=a[2], tag=a[3]))
            self.ret(1)
        elif address in (0x2195efc, 0x21964fc, 0x2195afc) and self.builder_native:
            name = {0x2195efc: 'write_control_u8', 0x21964fc: 'write_address_u16',
                    0x2195afc: 'write_function_list'}[address]
            self.events.append(dict(event=name, value=list(self.functions) if address==0x2195afc else a[1]))
            self.ret(1)
        elif address == 0x21929c8 and self.builder_native:
            self.events.append(dict(event='notification_property_valid', value=a[1]))
            self.ret()
        elif address == 0x2191e40 and self.builder_native:
            self.events.append(dict(event='send_boundary'))
            self.ret(1)
        elif self.plt[0] <= address < self.plt[1]:
            raise AssertionError(f'Unmodeled external call {address:#x}')

    def call(self, address, *args):
        for reg, value in zip(REGS, (*args, 0, 0, 0, 0)):
            self.u.reg_write(reg, value)
        self.u.reg_write(UC_ARM_REG_SP, STACK+0xf000)
        self.u.reg_write(UC_ARM_REG_LR, END)
        self.u.emu_start(address, END, count=20000)
        assert self.u.reg_read(UC_ARM_REG_PC) == END, 'Instruction bound exceeded'
        return self.u.reg_read(UC_ARM_REG_R0)


def verify(path):
    lab = Lab(path)
    cases = []
    def save(name):
        cases.append(dict(name=name, events=list(lab.events),
                          valid=bool(lab.u.mem_read(OBJ+0x60, 1)[0]), timer=lab.r32(OBJ+0x64)))
    # Verify shared slots from three actual vtables, not guessed C++ labels.
    tables = {}
    for name in ('CEngineSpeed2', 'CVehicleDynamicEngine', 'CVehicleDynamicEngineScaling'):
        symbol = f'_ZTVN11CPxyVehicle{len(name)}{name}E'
        address, size = lab.symbols[symbol]
        words = struct.unpack('<'+'I'*(size//4), lab.u.mem_read(address, size))
        assert words[15:17] == (0x21927dc, 0x2191a0c)
        tables[name] = dict(vtable=hex(address), status_handler=hex(words[8]))
    for function in (0xcd0, 0xc7b, 0xc7a):
        lab.reset()
        lab.u.mem_write(OBJ+0x18, struct.pack('<H', function))
        assert lab.call(0x21927dc, OBJ) == 1
        assert lab.events[-1]['functions'] == [function]
        assert lab.events[-1]['control'] == 1
        save(f'subscribe_{function:03x}')
    lab.reset(comm=1)
    assert lab.call(0x21927dc, OBJ) == 1 and not lab.events
    save('communication_not_ready_suppresses_subscription')
    lab.reset()
    lab.call(0x21929c8, OBJ, 0)
    assert lab.events[0]['interval'] == 16000 and lab.r32(OBJ+0x64) == 0x42
    save('invalid_observed_property_arms_recovery')
    lab.events.clear()
    lab.call(0x21929c8, OBJ, 1)
    assert [e['event'] for e in lab.events] == ['timer_cancel'] and lab.r32(OBJ+0x64) == 0
    save('valid_property_cancels_recovery')
    for observers, comm in ((0,2),(1,1)):
        lab.reset(observers=observers, comm=comm)
        lab.call(0x21929c8, OBJ, 0)
        assert not lab.events
        save(f'invalid_no_timer_observers_{observers}_comm_{comm}')
    lab.reset(timer=0x42)
    lab.call(0x2192b7c, OBJ)
    assert [e['event'] for e in lab.events] == ['timer_update','timer_update','notification_request']
    save('recovery_callback_renews_notification_without_unsubscribe')
    lab.reset(observers=0)
    lab.call(0x2192b7c, OBJ)
    assert not lab.events
    save('recovery_callback_without_observers_does_nothing')
    for observers, ready_state, valid in ((1,2,False),(0,2,False),(1,1,False),(1,2,True)):
        lab.reset(observers=observers, comm=ready_state, valid=valid, timer=0x42)
        lab.call(0x2192010, OBJ)
        renews = observers==1 and ready_state==2 and not valid
        assert sum(e['event']=='notification_request' for e in lab.events) == int(renews)
        if renews:
            assert lab.events[0]['callback']=='0x2192010'
            assert lab.r32(OBJ+0x68)==32000
        else:
            assert not lab.events and lab.r32(OBJ+0x64)==0
        save(f'actual_timer_callback_observers_{observers}_owner_{ready_state}_valid_{valid}')
    lab.reset()
    assert lab.call(0x2191a0c, OBJ) == 1 and not lab.events
    save('examined_release_slot_is_noop')
    lab.reset()
    assert lab.call(0xf50acc, OBJ) == 1
    registrations = [e for e in lab.events if e['event']=='observer_registration']
    assert [e['offset'] for e in registrations] == ['0x3764','0x37f0','0x5108']
    assert lab.events[-1] == dict(event='sport_timer_timing', first=200, second=0)
    save('sport_device_registers_three_observers_and_separate_timer')
    for name, entry, active, expected in (('active',0xf507bc,1,0x16),('inactive',0xf507bc,0,0x17),('timer',0xf50814,0,0x16)):
        lab.reset()
        lab.w32(OBJ+0x44,OWNER)
        lab.call(entry,OBJ,active)
        assert lab.events[-1]==dict(event='sport_control_send_boundary',offset='0x470',value=expected,argument1=1,destination='0xffff')
        save(f'sport_control_{name}')
    lab.reset()
    lab.call(0xf50814,OBJ)
    assert not lab.events
    save('sport_timer_without_control_proxy_does_nothing')
    for valid in (False, True):
        lab.reset(observers=0, valid=valid)
        lab.observe_native = True
        assert lab.call(0x2192434, OBJ+0x4c, OBJ+0x800, OBJ+0x800, STUB+20) == 1
        assert sum(e['event']=='notification_request' for e in lab.events) == 1
        assert sum(e['event']=='cached_value_delivered' for e in lab.events) == int(valid)
        save(f'first_observer_valid_{valid}')
        lab.events.clear()
        assert lab.call(0x2192434, OBJ+0x4c, OBJ+0x900, OBJ+0x900, STUB+20) == 1
        assert not any(e['event']=='notification_request' for e in lab.events)
        save(f'second_observer_valid_{valid}')
    lab.reset()
    lab.builder_native = True
    lab.functions = [0xcd0]
    supplied_list = OBJ+0x800
    lab.w32(supplied_list, VT+0x400)
    lab.w32(VT+0x400+0x1c, STUB+16)
    assert lab.call(0x2180f44, OWNER+0xfc, 1, 0x205e, supplied_list) == 1
    assert lab.events[:4] == [dict(event='message_header', operation=0, tag=0),
                             dict(event='write_control_u8', value=1),
                             dict(event='write_address_u16', value=0x205e),
                             dict(event='write_function_list', value=[0xcd0])]
    save('native_notification_builder_reaches_send_boundary')
    # Native validity getter has no wall-clock or age check. Cache bytes remain
    # valid until explicit invalidation; this is not an acceptable shift-light
    # freshness policy by itself.
    lab.reset(valid=True)
    assert all(lab.call(0x2191910, OBJ)==1 for _ in range(100))
    save('validity_getter_reads_bit_without_timer_or_io')
    for valid in (False, True):
        lab.reset()
        lab.w32(OBJ+0x40, OWNER)
        lab.u.mem_write(OWNER+0x37a4+0x60, bytes([valid]))
        for raw in (0, 42, 100, 101, 255):
            lab.u.mem_write(OWNER+0x37a4+0x78, bytes([raw,raw]))
            for entry in (0xf51128, 0xf51184):
                assert lab.call(entry, OBJ) == (raw if valid and raw<=100 else 255)
        assert all(e['event']=='property_error' for e in lab.events)
        save(f'native_sport_getters_use_cached_validity_{valid}')
    return dict(passed=True, hmi_sha256=SHA, cases_passed=len(cases), vtables=tables, cases=cases,
                boundaries=['synthetic objects and communication state', 'observer storage and dispatch',
                            'framework service and timer interfaces', 'list/stream serialization and send',
                            'logging and C++ runtime helpers'],
                limits='Original property decisions and sport initialization execute under Unicorn. Owner+0x58 state2 is a native provider readiness gate; its connection to the separate DSI communication-state attribute is not traced here. No full HMI boot, DSI server, ECU, vehicle I/O, real timer units, source cadence, source age, or deployed notification acceptance established. Examined release virtual slot is a no-op; do not describe renewal as an unsubscribe/resubscribe pair.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hmi', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.hmi)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(passed=result['passed'], cases_passed=result['cases_passed'], output=str(args.output))))
