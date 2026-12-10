import os,json,sqlite3,datetime as dt,uuid,urllib.request
from pathlib import Path
UTC=dt.timezone.utc
NOW=lambda:dt.datetime.now(UTC).isoformat()
DB=Path(__file__).with_name('demo_cjds.sqlite')
class Demo:
 def __init__(self,path=DB):
  self.path=path
  with sqlite3.connect(path) as c:c.execute('create table if not exists events(id text primary key, customer text, payload text)')
 def put(self,e):
  with sqlite3.connect(self.path) as c:
   old=c.execute('select payload from events where id=?',(e['event_id'],)).fetchone()
   if old:
    if json.loads(old[0])!=e: raise ValueError('Conflicting event ID')
    return {'duplicate':True}
   c.execute('insert into events values(?,?,?)',(e['event_id'],e['customer_id'],json.dumps(e)))
  return {'duplicate':False}
 def get(self,customer):
  with sqlite3.connect(self.path) as c:return [json.loads(r[0]) for r in c.execute('select payload from events where customer=?',(customer,))]
class Gateway:
 # Contract for tenant-specific Cisco mapping adapter, not a native Cisco schema.
 def call(self,operation,data):
  url=os.environ['CJDS_ADAPTER_URL']; token=os.environ['CJDS_ADAPTER_TOKEN']
  if not url.startswith('https://'):raise ValueError('HTTPS required')
  req=urllib.request.Request(url,data=json.dumps({'operation':operation,**data}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=10) as r:return json.load(r)
 def get(self,customer):return self.call('get_events',{'customer_id':customer})['events']
 def put(self,event):return self.call('put_event',{'event':event})
def store():
 mode=os.getenv('MODE','demo')
 if mode=='demo':return Demo()
 if mode=='adapter':return Gateway()
 raise ValueError('Unknown MODE')
def ingest(s,customer,interaction,summary,timestamp):
 if not customer or not interaction or not isinstance(summary,dict):raise ValueError('Missing identity, interaction or summary')
 dt.datetime.fromisoformat(timestamp.replace('Z','+00:00'))
 allowed=['issue_id','contact_reason','actions_taken','resolution_status','commitments','cancellation_intent','customer_sentiment','supervisor_pending','next_steps']
 clean={k:summary[k] for k in allowed if k in summary}
 if not clean.get('issue_id'):raise ValueError('Stable issue_id required; do not guess issue linkage')
 return s.put({'event_id':'PCS:'+interaction,'customer_id':customer,'interaction_id':interaction,'event_type':'POST_CALL_SUMMARY','timestamp':timestamp,'summary':clean})
def brief(s,customer):
 events=sorted(s.get(customer),key=lambda e:(e['timestamp'],e['event_id']))
 groups={}
 for e in events:
  if e['event_type']=='POST_CALL_SUMMARY':groups.setdefault(e['summary']['issue_id'],[]).append(e)
 issues=[]
 for key,rows in groups.items():
  latest=rows[-1]['summary']; status=latest.get('resolution_status','UNKNOWN'); commitments={}
  for row in rows:
   for c in row['summary'].get('commitments',[]):
    if c.get('id'):commitments[c['id']]=c
  recovery=[e for e in events if e.get('issue_id')==key and e['event_type']=='RECOVERY_OUTCOME' and e['timestamp']>=rows[-1]['timestamp']]
  verified=bool(recovery and recovery[-1].get('status')=='VERIFIED_RESOLVED' and recovery[-1].get('evidence'))
  missed=sum(c.get('status')=='MISSED' for c in commitments.values()); pending=[c for c in commitments.values() if c.get('status') in ('PENDING','UNKNOWN')]
  score=0 if verified or status=='RESOLVED' else min(100,20*(len(rows)>=2)+25*(status in ('UNRESOLVED','PARTIAL'))+15*missed+25*(latest.get('cancellation_intent') is True)+20*(latest.get('supervisor_pending') is True)+10*(latest.get('customer_sentiment')=='NEGATIVE'))
  issues.append(dict(issue_id=key,contacts=len(rows),status='VERIFIED_RESOLVED' if verified else status,missed=missed,pending=pending,score=score,latest=latest))
 score=max((i['score'] for i in issues),default=0)
 route='PRIORITY_RECOVERY' if score>=80 else 'RETENTION' if score>=60 else 'ASSISTED' if score>=30 else 'STANDARD'
 return dict(customer_id=customer,history_available=bool(groups),score=score,route=route,issues=issues,events=events,recommendation='Review outstanding commitments, verify current status and agree next action' if score else 'Confirm current reason for contact')
def outcome(s,customer,issue,status,evidence):
 if status not in ('PLAN_CREATED','IN_PROGRESS','VERIFIED_RESOLVED','FAILED'):raise ValueError('Invalid status')
 if not evidence.strip():raise ValueError('Evidence or plan details required')
 if issue not in [i['issue_id'] for i in brief(s,customer)['issues']]:raise ValueError('Unknown issue')
 return s.put(dict(event_id=str(uuid.uuid4()),customer_id=customer,issue_id=issue,event_type='RECOVERY_OUTCOME',timestamp=NOW(),status=status,evidence=evidence))
def seed(s):
 for i in range(3):
  stamp=f'2026-12-0{7+i}T10:00:00+00:00'
  commitments=[{'id':f'visit{j}','action':'Technician visit','status':'MISSED' if j<i else 'PENDING'} for j in range(i+1)]
  ingest(s,'3003001',f'DEMO{i+1}',dict(issue_id='OUTAGE1',contact_reason='Broadband outage',resolution_status='UNRESOLVED',commitments=commitments,supervisor_pending=i==2,customer_sentiment='NEGATIVE'),stamp)
