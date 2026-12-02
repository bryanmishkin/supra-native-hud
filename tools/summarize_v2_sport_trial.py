#!/usr/bin/env python3
"""Read-only V2 journal summary. Never connects to a vehicle or certifies calibration."""
import argparse,hashlib,json,math,statistics
from pathlib import Path
from run_v1_validation import worker_result

def summarize(journal,result,provenance):
 if provenance not in ('synthetic','vehicle-unverified'):raise ValueError('Explicit evidence provenance required')
 rows=[]
 for line in journal.splitlines():
  if not line.strip():continue
  row=json.loads(line)
  if not isinstance(row,dict):raise ValueError('Journal row must be an object')
  rows.append(row)
 final=worker_result(result)
 samples=[r['sample_ms'] for r in rows if 'sample_ms' in r]
 if any(type(t) is not int or t<0 for t in samples):raise ValueError('Invalid RPM sample timestamp')
 gaps=[b-a for a,b in zip(samples,samples[1:])]
 sport=[r for r in rows if r.get('factory_sport') is True]
 def field(name):
  available=[];states=[]
  for row in sport:
   state=row.get(name+'_valid')
   if type(state) is not bool:raise ValueError('Missing/invalid validity flag')
   states.append(state)
   if state:
    value=row.get(name)
    if type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=2000:raise ValueError('Invalid available performance value')
    available.append(value)
  return dict(records=len(states),available=len(available),unavailable=len(states)-len(available),availability_losses=sum(a and not b for a,b in zip(states,states[1:])),minimum=min(available) if available else None,maximum=max(available) if available else None)
 requests=[r['request'] for r in rows if 'request' in r]
 acks=[r['ack'] for r in rows if 'ack' in r]
 gear_rows=[r for r in rows if r.get('factory_gear') is True]
 gear_codes={};mapped=0
 for row in gear_rows:
  raw=row.get('raw');flag=row.get('mapped');stamp=row.get('gear_sample_ms')
  if type(raw) not in (int,float) or not math.isfinite(raw) or raw!=int(raw) or not 0<=raw<=255 or type(flag) is not bool or type(stamp) is not int or stamp<0:raise ValueError('Invalid gear record')
  gear_codes[str(int(raw))]=gear_codes.get(str(int(raw)),0)+1;mapped+=flag
 pressure_rows=[r for r in rows if r.get('v2_frame') is True];pressure_values=[]
 for row in pressure_rows:
  if type(row.get('boost_visible')) is not bool:raise ValueError('Invalid boost visibility')
  if row['boost_visible']:
   value=row.get('boost_psi')
   if type(value) not in (int,float) or not math.isfinite(value):raise ValueError('Invalid visible boost')
   pressure_values.append(value)
 out=dict(journal_sha256=hashlib.sha256(journal).hexdigest(),worker_result_sha256=hashlib.sha256(result).hexdigest(),provenance=provenance,calibration_verified=False,power=field('power'),torque=field('torque'),rpm_samples=len(samples),rpm_monotonic=all(g>0 for g in gaps) if gaps else None,median_rpm_sample_gap_ms=statistics.median(gaps) if gaps else None,max_rpm_sample_gap_ms=max(gaps) if gaps else None,request_count=len(requests),ack_count=len(acks),all_requests_acknowledged=bool(requests) and len(set(requests))==len(requests) and requests==acks,worker_reason=final.get('reason'),worker_reported_cleanup=final.get('cleanup_verified') is True and final.get('shared_instance_preserved') is True,visual_cleanup_confirmed=False,limits=['Availability describes worker records, not independently measured engine output.','Availability losses may be stale input, unit/configuration changes, or errors; existing logs do not distinguish their causes.','Cleanup flags are worker reports; visual car confirmation and V1 return verification remain separate.','RPM source timestamps do not measure optical windshield refresh.'])
 out['gear']=dict(records=len(gear_rows),raw_code_counts=gear_codes,mapped_records=mapped,vehicle_mapping_verified=False,display_freshness_verified=False)
 out['boost']=dict(records=len(pressure_rows),visible_records=len(pressure_values),minimum=min(pressure_values) if pressure_values else None,maximum=max(pressure_values) if pressure_values else None,calibration_verified=False)
 out['limits'].append('Gear mapped records are enum recognition, not proof of freshness, visibility or correct manual-car numbering. Raw code counts include invalid/unavailable records; compare with observed cluster gear.')
 return out

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('journal','worker-result','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--provenance',choices=('synthetic','vehicle-unverified'),required=True)
 a=p.parse_args();report=summarize(a.journal.read_bytes(),a.worker_result.read_bytes(),a.provenance)
 with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report))
if __name__=='__main__':main()
