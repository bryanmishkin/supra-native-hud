#!/usr/bin/env python3
"""Verify five candidate factory properties in the retained Supra HMI.

This executes original ARM status decoders with the same disclosed stream and
notification fixtures as the existing sport/gear tests. Constructor registration
is checked by static instruction/relocation analysis, not a whole HMI boot.
No vehicle connection, live-value claim, unit conversion or firmware write occurs.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

import capstone
import unicorn
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_ARM
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_R2, UC_ARM_REG_SP,
)

HMI_SHA = "fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935"
BASE_SHA = "14d7681c9aa012d91c6ae5192c1dbbdb0b2c1f293f38382383d9ebe485503bfa"
PROPERTIES = [
    # Names and addresses come from the original ELF symbols and instructions.
    dict(name="OilTemperature", symbol="_ZTVN11CPxyVehicle15COilTemperatureE",
         decoder=0x2461B18, init=0x247BD30, registration=0x2478A24,
         object_offset=0x50BC, function_id=0xCE8, fields=1, width=1),
    dict(name="EngineTemperature", symbol="_ZTVN11CPxyVehicle18CEngineTemperatureE",
         decoder=0x2462A54, init=0x247B28C, registration=0x24787AC,
         object_offset=0x4084, function_id=0xCB8, fields=2, width=1),
    dict(name="TyrePressure", symbol="_ZTVN11CPxyVehicle13CTyrePressureE",
         decoder=0x2464864, init=0x2479BEC, registration=0x24782AC,
         object_offset=0x1EC8, function_id=0xC02, fields=4, width=2),
    dict(name="TyreTemperature", symbol="_ZTVN11CPxyVehicle16CTyreTemperatureE",
         decoder=0x2464600, init=0x2479EC8, registration=0x24782FC,
         object_offset=0x20AC, function_id=0xC09, fields=4, width=2),
    dict(name="Battery2", symbol="_ZTVN11CPxyVehicle9CBattery2E",
         decoder=0x24621F8, init=0x247B82C, registration=0x24788F8,
         object_offset=0x48FC, function_id=0xCD9, fields=1, width=1),
]


class NativeImage:
    def __init__(self, path, expected):
        self.data = path.read_bytes()
        if hashlib.sha256(self.data).hexdigest() != expected:
            raise ValueError("Unexpected firmware identity: " + path.name)
        self.handle = path.open("rb")
        self.elf = ELFFile(self.handle)
        self.symbols = {s.name: s for s in self.elf.get_section_by_name(".dynsym").iter_symbols()}
        self.relocations = {}
        for section in self.elf.iter_sections():
            if section["sh_type"] not in ("SHT_REL", "SHT_RELA"):
                continue
            symbols = self.elf.get_section(section["sh_link"])
            for relocation in section.iter_relocations():
                symbol = symbols.get_symbol(relocation["r_info_sym"])
                if symbol.name.startswith("_ZTVN11CPxyVehicle"):
                    self.relocations[relocation["r_offset"]] = (symbol.name, symbol["st_value"])

    def read(self, address, size):
        for segment in self.elf.iter_segments():
            start = segment["p_vaddr"]
            if start <= address and address + size <= start + segment["p_filesz"]:
                offset = segment["p_offset"] + address - start
                return self.data[offset:offset + size]
        raise ValueError("Unmapped file address: " + hex(address))

    def u32(self, address):
        return struct.unpack("<I", self.read(address, 4))[0]


def check_registration(image, prop):
    """Follow real constructor literals, ELF relocation, vtable store and registration."""
    disassembler = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    disassembler.detail = True
    # The retained constructor computes this GOT base using its own PC literal.
    instruction = next(disassembler.disasm(image.read(0x2478CE8, 4), 0x2478CE8))
    assert instruction.mnemonic == "ldr" and instruction.op_str == "r5, [pc, #0xff4]"
    got = (0x2478CF8 + 8 + image.u32(instruction.address + 8 + instruction.operands[1].mem.disp)) & 0xFFFFFFFF
    assert got == 0x39E7930
    symbol = image.symbols[prop["symbol"]]
    vtable = symbol["st_value"]
    assert symbol["st_size"] == 68 and image.u32(vtable + 8 * 4) == prop["decoder"]
    vehicle = 0x10000000  # Symbolic object base only, not an observed vehicle address.
    registers = {"r4": vehicle, "r5": got}
    observed_store = None
    relocation_used = None
    instructions = []

    def value(ins, op):
        if op.type == ARM_OP_IMM:
            return op.imm
        if op.type == ARM_OP_REG:
            name = ins.reg_name(op.reg)
            return ins.address + 8 if name == "pc" else registers[name]
        raise ValueError("Unsupported operand")

    def address(ins, op):
        assert op.type == ARM_OP_MEM
        base = ins.reg_name(op.mem.base)
        result = (ins.address + 8 if base == "pc" else registers[base]) + op.mem.disp
        if op.mem.index:
            assert op.shift.value == 0
            result += registers[ins.reg_name(op.mem.index)]
        return result & 0xFFFFFFFF

    for ins in disassembler.disasm(image.read(prop["init"], 128), prop["init"]):
        instructions.append([hex(ins.address), ins.mnemonic, ins.op_str])
        ops = ins.operands
        if ins.mnemonic in ("mov", "movw"):
            registers[ins.reg_name(ops[0].reg)] = value(ins, ops[1])
        elif ins.mnemonic in ("add", "sub"):
            left, right = value(ins, ops[1]), value(ins, ops[2])
            registers[ins.reg_name(ops[0].reg)] = (left + right if ins.mnemonic == "add" else left - right) & 0xFFFFFFFF
        elif ins.mnemonic == "ldr":
            source = address(ins, ops[1])
            if source in image.relocations:
                name, resolved = image.relocations[source]
                assert name == prop["symbol"]
                relocation_used = source
            else:
                resolved = image.u32(source)
            registers[ins.reg_name(ops[0].reg)] = resolved
        elif ins.mnemonic in ("str", "strb"):
            target = address(ins, ops[1])
            if value(ins, ops[0]) == vtable + 8:
                assert ins.mnemonic == "str"
                observed_store = target - vehicle
                break
        else:
            raise ValueError("Unmodeled constructor instruction: " + ins.mnemonic)
    assert relocation_used is not None and observed_store == prop["object_offset"]

    registers = {"r4": vehicle}
    registration_instructions = list(disassembler.disasm(image.read(prop["registration"], 20), prop["registration"]))
    for ins in registration_instructions[:-1]:
        ops = ins.operands
        if ins.mnemonic in ("mov", "movw"):
            registers[ins.reg_name(ops[0].reg)] = value(ins, ops[1])
        elif ins.mnemonic == "add":
            registers[ins.reg_name(ops[0].reg)] = value(ins, ops[1]) + value(ins, ops[2])
        else:
            raise ValueError("Unexpected property-registration instruction")
    call = registration_instructions[-1]
    assert call.mnemonic == "bl" and call.operands[0].imm == 0x21918F4
    assert registers["r0"] == vehicle + observed_store and registers["r1"] == vehicle
    assert registers["r2"] == prop["function_id"]
    return dict(vtable=hex(vtable), decoder=hex(prop["decoder"]),
                object_offset=hex(observed_store), got_relocation=hex(relocation_used),
                function_id=hex(prop["function_id"]),
                constructor_analysis="Static native instructions and ELF relocation; constructor not executed",
                vtable_store_instructions=instructions,
                registration_instructions=[[hex(i.address), i.mnemonic, i.op_str] for i in registration_instructions])


def execute_decoder(image, base, prop):
    cpu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    for address, size in [(0x2461000, 0x4000), (0x2191000, 0x2000),
                          (0x2195000, 0x2000), (0x2182000, 0x1000),
                          (0x25B000, 0x1000), (0x210000, 0x1000)]:
        cpu.mem_map(address, size)
        cpu.mem_write(address, image.read(address, size))
    cpu.mem_map(0x5003A000, 0x1000)
    cpu.mem_write(0x5003A000, base.read(0x3A000, 0x1000))
    scalar = base.symbols["_Z10readUInt16P10IHmiStreamRt"]
    assert scalar["st_value"] == 0x3A77C and scalar["st_size"] == 92
    obj, msg, table, read_cb, end, stack = (0x10000000, 0x10001000, 0x10002000, 0x10003000, 0x10004000, 0x10010000)
    cpu.mem_map(obj, 0x5000)
    cpu.mem_map(stack, 0x10000)
    cpu.mem_write(msg + 12, struct.pack("<I", table))
    cpu.mem_write(table + 8, struct.pack("<I", read_cb))
    state = {}

    def ret(result=None):
        if result is not None:
            cpu.reg_write(UC_ARM_REG_R0, result)
        cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))

    def hook(uc, address, size, unused):
        if address == end:
            uc.emu_stop()
        elif address == read_cb:
            count = uc.reg_read(UC_ARM_REG_R2)
            start = state["position"]
            if start + count > len(state["payload"]):
                ret(0)
            else:
                uc.mem_write(uc.reg_read(UC_ARM_REG_R1), state["payload"][start:start + count])
                state["position"] += count
                ret(1)
        elif address == 0x210574:
            uc.reg_write(UC_ARM_REG_PC, 0x5003A77C)  # Real imported UInt16 routine.
        elif address == 0x21929C8:
            state["valid"] = bool(uc.reg_read(UC_ARM_REG_R1))
            ret()
        elif address == 0x21824AC:
            state["notifications"] += 1
            ret()
        elif address == 0x21954D0:
            state["error"] = uc.reg_read(UC_ARM_REG_R1)
            ret(0)

    cpu.hook_add(UC_HOOK_CODE, hook)

    def run(payload):
        state.clear()
        state.update(payload=payload, position=0, valid=True, notifications=0, error=None)
        cpu.mem_write(obj, b"\xA5" * 256)
        cpu.mem_write(msg + 8, b"\x0c")
        cpu.reg_write(UC_ARM_REG_R0, obj)
        cpu.reg_write(UC_ARM_REG_R1, msg)
        cpu.reg_write(UC_ARM_REG_SP, stack + 0xF000)
        cpu.reg_write(UC_ARM_REG_LR, end)
        cpu.emu_start(prop["decoder"], end, count=2000)
        assert cpu.reg_read(UC_ARM_REG_PC) == end
        width, fields = prop["width"], prop["fields"]
        values = list(struct.unpack("<" + ("B" if width == 1 else "H") * fields, bytes(cpu.mem_read(obj + 0x78, width * fields))))
        return cpu.reg_read(UC_ARM_REG_R0), values, dict(state)

    width, fields = prop["width"], prop["fields"]
    values_to_test = list(range(256)) if width == 1 else sorted(set([0, 1, 0x7F, 0x80, 0xFF, 0x100, 0x1234, 0x7FFF, 0x8000, 0xFFFE, 0xFFFF] + [1 << bit for bit in range(16)]))
    cases = 0
    for field in range(fields):
        for raw in values_to_test:
            values = [37] * fields
            values[field] = raw
            payload = struct.pack(">" + ("B" if width == 1 else "H") * fields, *values)
            result, decoded, status = run(payload)
            assert result == 1 and decoded == values and status["valid"] and status["notifications"] == 2
            assert status["position"] == fields * width
            cases += 1
    payload = bytes([0xFF]) * (fields * width)
    result, decoded, status = run(payload)
    assert result == 1 and status["valid"] and decoded == [(1 << (width * 8)) - 1] * fields
    cases += 1
    for length in range(fields * width):
        result, _, status = run(payload[:length])
        assert result == 0 and not status["valid"] and status["notifications"] == 0
        cases += 1
    result, _, status = run(payload + b"\x12\x34")
    assert result == 1 and status["position"] == fields * width
    cases += 1
    return dict(native_cases_passed=cases, raw_fields=fields, field_bits=width * 8,
                consumed_payload_bytes=fields * width,
                wire_byte_order="big-endian" if width == 2 else "single bytes",
                raw_values_tested_per_field=len(values_to_test),
                all_ones_status="Accepted by the native status parser; physical sentinel semantics remain unverified",
                truncated_payload_status="Rejected; native parse-validity false; no observer notifications",
                trailing_bytes="Field parser leaves trailing bytes unread; whole-message framing not qualified here",
                units="Unverified", physical_field_meanings="Unverified beyond original property class name",
                live_publication="Unverified", vehicle_support="Unverified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hmi", type=Path)
    parser.add_argument("hmibase", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError("Refusing to overwrite prior evidence")
    image, base = NativeImage(args.hmi, HMI_SHA), NativeImage(args.hmibase, BASE_SHA)
    results = []
    for prop in PROPERTIES:
        registration = check_registration(image, prop)
        decoder = execute_decoder(image, base, prop)
        results.append(dict(property=prop["name"], symbol=prop["symbol"], registration=registration, decoder=decoder))
    report = dict(hmi_sha256=HMI_SHA, hmibase_sha256=BASE_SHA,
                  tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  unicorn_version=unicorn.__version__, capstone_version=capstone.__version__,
                  scope="Original ARM status-parser execution plus static constructor/registration proof. No factory feed, DME, full HMI, receiver or vehicle execution.",
                  modeled_helpers=["In-memory IHmiStream read callback", "Property parse-validity recording", "Observer-notification recording", "Native error recording"],
                  native_helpers=["HMI scalar validation", "libhmibase UInt16 read/conversion"],
                  properties=results, native_cases_passed=sum(r["decoder"]["native_cases_passed"] for r in results))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"properties":len(results), "native_cases_passed":report["native_cases_passed"], "output":str(args.output)}))


if __name__ == "__main__":
    main()
