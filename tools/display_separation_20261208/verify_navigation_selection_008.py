#!/usr/bin/env python3
"""Verify separate navigation-selection registrations in original receiver 008.

Executes the original registration initializer with only its registration
boundary intercepted. Reads the validated chart tables without altering them.
This is an internal dependency trace, not an external setting or pixel test.
"""

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1,
    UC_ARM_REG_R2, UC_ARM_REG_SP,
)

IMAGE_SHA256 = "4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e"
BASE = 0x10000
RAM = 0x3000000
STACK = RAM + 0xE000
STOP = RAM + 0xF000


def verify(image, hmiemu_root):
    raw = image.read_bytes()
    if hashlib.sha256(raw).hexdigest() != IMAGE_SHA256:
        raise ValueError("Requires the exact unmodified receiver 008 graphics application")
    data = bytes(BASE) + raw
    sys.path.insert(0, str(hmiemu_root.resolve()))
    from hmiemu.families.g30_high import statechart

    # The upstream locator uses a BMW-specific state name absent in this Supra
    # image. Only the parser's search anchor changes; no image bytes change.
    statechart.SWITCH_KI = b"Logic_NaviParentHUD.r.L.r1.NaviParentHUD_Off"
    chart = statechart.Chart(data)
    assert chart.n_trans == 10052
    assert len(chart.names_states) == 2736

    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    u.mem_map(BASE, (len(raw) + 4095) & ~4095)
    u.mem_write(BASE, raw)
    u.mem_map(RAM, 0x10000)
    registrations = []

    def hook(cpu, address, size, unused):
        signal, event, pointer = (
            cpu.reg_read(register)
            for register in (UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2)
        )
        value = bytes(cpu.mem_read(pointer, 1))[0] if BASE <= pointer < BASE + len(raw) else None
        registrations.append({
            "signal": hex(signal), "event": hex(event),
            "event_name": chart.names_events[event],
            "value": value,
            "value_pointer": hex(pointer),
            "call_site": hex((cpu.reg_read(UC_ARM_REG_LR) & ~1) - 4),
        })
        cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))

    u.hook_add(UC_HOOK_CODE, hook, begin=0x1911EE, end=0x1911EE)
    u.reg_write(UC_ARM_REG_SP, STACK)
    u.reg_write(UC_ARM_REG_LR, STOP | 1)
    u.emu_start(0x1A0B4B, STOP, count=100000)
    assert u.reg_read(UC_ARM_REG_PC) == STOP
    assert len(registrations) == 553
    wanted = {"0x16c", "0x16d", "0x7a", "0x7b"}
    selected = [row for row in registrations if row["event"] in wanted]
    assert {(r["signal"], r["event"], r["value"]) for r in selected} == {
        ("0x1da", "0x16c", 0), ("0x1da", "0x16d", 1),
        ("0x188", "0x7a", 0), ("0x188", "0x7b", 1),
    }

    def transition(k):
        native = chart.transition(k)
        return {
            "index": k,
            "required_states": [chart.names_states[s] for s in native["req"]],
            "forbidden_states": [chart.names_states[s] for s in native["forb"]],
            "guards": native["grd"],
            "target_states": [chart.names_states[s] for s in native["tgt"]],
            "raised_events": [hex(event) for event in native["raise"]],
            "actions": [
                {"id": hex(action), "entry": hex(struct.unpack_from(
                    "<I", data, 0x615314 + 4 * action)[0] & ~1)}
                for action in native["act"]
            ],
        }

    # Follow the complete explicit raised-event closure of the cluster-disable
    # event. Action implementation and any later animation callbacks are outside
    # this table-only closure and are not treated as executed or exhausted.
    queue, seen, chain = [0x16C], set(), []
    while queue:
        event = queue.pop(0)
        if event in seen:
            continue
        seen.add(event)
        assert len(seen) <= 32, "Unexpectedly large event closure"
        lo, hi = struct.unpack_from("<HH", data, chart.evt + 2 * event)
        rows = [transition(k) for k in range(lo, hi)]
        chain.append({"event": hex(event), "transitions": rows})
        queue.extend(int(e, 16) for row in rows for e in row["raised_events"])
    assert seen == {0x16C, 0x813, 0xA62, 0x13AC}
    assert chain[0]["transitions"][0]["target_states"] == [
        "TS_KombiSelection.r.KS.Navi.KS_Navi_Disable"]
    assert chain[1]["transitions"][0]["target_states"] == [
        "Logic_Navi.r.L.r1.Navi_Off"]
    assert all("HUD" not in state and "Hud" not in state
               for group in chain for row in group["transitions"]
               for state in row["target_states"])
    assert hashlib.sha256(bytes(u.mem_read(BASE, len(raw)))).hexdigest() == IMAGE_SHA256

    return {
        "passed": True, "image_sha256": IMAGE_SHA256,
        "initializer": "0x1a0b4a", "intercepted_boundary": "0x1911ee",
        "recorded_registration_count": len(registrations),
        "selection_registrations": selected,
        "chart_transition_count": chart.n_trans,
        "chart_state_count": len(chart.names_states),
        "cluster_disable_raised_event_closure": chain,
        "code_patches": 0, "image_bytes_unchanged": True,
        "external_ingress_executed": False, "rendered_pixels": False,
        "scope": "Original registration initializer executed; registration storage "
                 "and event dispatch intercepted. Validated static chart closure "
                 "shows a cluster navigation gate separate from the HUD selection "
                 "registration. No factory input producer, externally admitted "
                 "setting command, full state-engine execution, rendered separation "
                 "or preservation of other factory navigation is proved here.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--hmiemu-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = verify(args.image, args.hmiemu_root)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: 553 native registrations; distinct cluster/HUD selection signals; "
          "four-event cluster-disable chart closure. No external-input claim.")
