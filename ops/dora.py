"""Compute four course DORA metrics from actual observations, not placeholders."""
import json,sys
from datetime import datetime
from statistics import median
from pathlib import Path
def dt(s): return datetime.fromisoformat(s.replace('Z','+00:00'))
def calculate(data):
    start,end=dt(data['start']),dt(data['end'])
    days=(end-start).total_seconds()/86400
    if days<=0: raise ValueError('invalid window')
    deploy=[d for d in data['deployments'] if d['env']=='prod' and start<=dt(d['deployed_at'])<end]
    lead=[(dt(d['deployed_at'])-dt(d['commit_at'])).total_seconds()/3600 for d in deploy]
    if any(x<0 for x in lead): raise ValueError('negative lead time')
    failed=[d for d in deploy if d['failed']]
    recovery=[(dt(i['recovered_at'])-dt(i['started_at'])).total_seconds()/3600 for i in data['incidents'] if not i['simulated'] and start<=dt(i['started_at'])<end and i.get('recovered_at')]
    drills=[(dt(i['recovered_at'])-dt(i['started_at'])).total_seconds() for i in data['incidents'] if i['simulated'] and start<=dt(i['started_at'])<end and i.get('recovered_at')]
    if any(x<0 for x in recovery+drills): raise ValueError('negative recovery')
    return {'window_days':days,'prod_deployments':len(deploy),'deployments_per_week':len(deploy)*7/days,'median_lead_hours':median(lead) if lead else None,'change_failure_rate':len(failed)/len(deploy) if deploy else None,'median_recovery_hours':median(recovery) if recovery else None,'simulated_drill_seconds':drills}
if __name__=='__main__': print(json.dumps(calculate(json.loads(Path(sys.argv[1]).read_text())),indent=2))
