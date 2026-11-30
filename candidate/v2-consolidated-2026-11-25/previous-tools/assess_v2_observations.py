#!/usr/bin/env python3
"""Read-only, fail-closed evidence assessment. No safety certification or car I/O."""
import argparse, json
from pathlib import Path

def assess(o):
    errors=[]
    def mapping(value, label):
        if not isinstance(value,dict):
            errors.append('malformed:'+label)
            return {}
        return value
    o=mapping(o,'observations')
    b,static,demo,live,cleanup,gear,boost=[mapping(o.get(k,{}),k) for k in ('baseline','extent','demo','rpm','restoration','gear','boost')]
    t64=mapping(static.get('64',{}),'extent.64')
    t68=mapping(static.get('68',{}),'extent.68')
    def yes(d,*names):return all(d.get(k) is True for k in names)
    geometry=('windshield_full_pair','right_rail_complete')
    safety=('factory_unchanged','protocol_clean','visual_clear')
    identity=not errors and yes(b,'parked','identity_008_verified','fifteen_files_verified','v1_cooperative_stop','both_displays_normal','factory_overlays_closed','candidate_target_audited')
    ext64=identity and yes(t64,*geometry,*safety)
    ext68=ext64 and t68.get('attempted') is True and yes(t68,*geometry,*safety)
    selected=None
    if not ext64:
        disposition='blocked_no_valid_64_control'
    elif ext68:
        disposition='accepted_68'; selected=68
    elif t68.get('attempted') is False and all(t68.get(k) is None for k in geometry+safety):
        disposition='explicitly_not_attempted'; selected=64
    elif t68.get('attempted') is True and yes(t68,*safety) and all(type(t68.get(k)) is bool for k in geometry) and any(t68[k] is False for k in geometry):
        disposition='clean_optical_rejection'; selected=64
    else:
        disposition='blocked_unknown_or_unclean_68'
    blockers=list(errors)
    if not identity: blockers.append('identity_or_admission_unverified')
    if not ext64: blockers.append('64_control_unverified')
    if ext64 and selected is None: blockers.append('68_attempt_or_restoration_uncertain_no_fallback')
    def metrics(d,key,low,high,n,strict_low=False):
        a=d.get(key)
        # Finite numeric values only; comparisons also reject NaN, infinity and oversized integers without conversion.
        return isinstance(a,list) and len(a)>=n and all(type(v) in (int,float) and (low<v if strict_low else low<=v) and v<=high for v in a)
    def width_matches(d):return selected is not None and type(d.get('tail_width')) is int and d['tail_width']==selected
    flash=width_matches(demo) and yes(demo,'synthetic_only','single_lamp','factory_unchanged','both_displays_observed','protocol_clean','visual_clear','no_visible_dropouts') and metrics(demo,'video_half_period_ms',190,310,4)
    rpm=flash and width_matches(live) and yes(live,'real_rpm','readable','factory_unchanged','no_visible_dropouts','protocol_clean','visual_clear') and metrics(live,'sample_gap_ms',0,300,4,strict_low=True) and metrics(live,'sample_age_at_ack_ms',0,300,4)
    restored=not errors and yes(cleanup,'fifteen_files_unchanged','v1_visible','rpm_frames_advancing','heartbeat_advancing','healthy_supervisor','both_displays_normal','owned_resources_absent')
    gear_ok=identity and yes(gear,'independently_verified_manual_1_to_6','freshness_and_neutral_verified')
    boost_ok=identity and yes(boost,'independent_pressure_reference','range_and_units_verified','freshness_verified')
    return dict(identity_and_admission=identity,selected_tail_width=selected,extent64_pass=ext64,extent68_pass=ext68,extent68_disposition=disposition,admission_blockers=blockers,flash_optical_pass=flash,rpm_optical_pass=rpm,v1_restoration_pass=restored,manual_gear_validated=gear_ok,boost_calibrated=boost_ok,compact_parked_gate_pass=bool(rpm and restored),all_requested_telemetry_verified=gear_ok and boost_ok,production_road_use_approved=False,adaptive_v3_in_scope=False,larger_custom_binding_proven=False,scope='Operator observations and evidence checklist, not independent optical verification or road-use approval. Missing values fail closed; no fallback after uncertain 68 trial.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('observations',type=Path);a=p.parse_args();print(json.dumps(assess(json.loads(a.observations.read_text())),indent=2))
