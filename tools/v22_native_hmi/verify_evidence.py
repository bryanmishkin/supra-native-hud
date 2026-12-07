#!/usr/bin/env python3
"""Audit recorded native menus; does not launch or connect to any runtime."""
import argparse, hashlib, json, re
from pathlib import Path
from PIL import Image

def verify(run):
    raw=(run/"serial.log").read_bytes();s=raw.decode(errors="replace")
    split=s.index("SUPRA_EMULATED_RESTART_OLD_PID_GONE")
    before,after=s[:split],s[split:]
    for callback in ("toggleDashboard","toggleEnabled","toggle","lowerRpm","higherRpm","rpmFocus","focus"):
        if "SUPRA_NATIVE_CALLBACK "+callback+"\n" not in before.replace("\r",""):
            raise ValueError("Missing native action: "+callback)
    for state in ("dashboard=0 enabled=1 flash=0 rpm=6500", "dashboard=0 enabled=0 flash=1 rpm=6500", "rpm=6400", "rpm=6600", "rpm=6700"):
        if state not in before:raise ValueError("Missing state: "+state)
    expected="dashboard=0 enabled=0 flash=1 rpm=6700"
    if expected not in after:raise ValueError("Saved state not read by fresh application")
    for value in ("dashboard-mode off","shift-light-enabled off","shift-mode flash","shift-rpm 6700"):
        if value not in before or value not in after:raise ValueError("Missing persisted value: "+value)
    if "SUPRA_NATIVE_INPUT_FOCUS_READY" not in before or "SUPRA_NATIVE_INPUT_FOCUS_READY" not in after:
        raise ValueError("Native input subscription missing")
    first=re.search(r"HmiMain3D exec process pid=(\d+)",before)
    second=re.search(r"IDRIVE_ANGLE_PROVIDER_HANDSHAKE pid=(\d+)",after)
    if not first or not second:raise ValueError("Missing HMI launch identities")
    clients={first.group(1),second.group(1)}
    if len(clients)!=2:raise ValueError("Expected two distinct native HMI processes")
    if s.count("SUPRA_NATIVE_RESTART_REQUEST")!=1:raise ValueError("Restart was not one-shot")
    captures=[]
    for name in ("01-main-defaults","03-shift-disabled-flash-saved","05-rpm-6600", "06-main-return", "09-rpm-6700-saved","10-main-after-restart","11-rpm-after-restart"):
        p=run/(name+".png");im=Image.open(p)
        if im.size!=(1440,540):raise ValueError("Unexpected screenshot dimensions")
        if not (run/(name+".native.html")).exists():raise ValueError("Missing native scene snapshot")
        captures.append(dict(name=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    return dict(native_actions=True,saved_state_after_process_restart=True,native_process_ids=sorted(clients),serial_sha256=hashlib.sha256(raw).hexdigest(),screenshots=captures,
        screenshot_check="Identity and dimensions only; manual visual review is separate. Post-restart RPM screenshot11 is blank despite native model6700; visible post-restart RPM is unverified.",
        scope="Actual retained HmiMain3D in modified offline platform fixture; not physical knob or full head-unit reboot qualification")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("run",type=Path);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    result=verify(a.run)
    with a.output.open("x") as f:json.dump(result,f,indent=2);f.write("\n")
    print(json.dumps(result))
if __name__=="__main__":main()
