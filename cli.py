import argparse,json
from recovery import *
p=argparse.ArgumentParser();p.add_argument('action',choices=['seed','brief','ingest','outcome']);p.add_argument('--customer',default='3003001');p.add_argument('--file');p.add_argument('--issue');p.add_argument('--status');p.add_argument('--evidence',default='');a=p.parse_args();s=store()
if a.action=='seed':
 if os.getenv('MODE','demo')!='demo':p.error('Seed restricted to demo')
 seed(s);print('Seeded')
elif a.action=='brief':print(json.dumps(brief(s,a.customer),indent=2))
elif a.action=='ingest':
 d=json.load(open(a.file));print(ingest(s,a.customer,d['interaction_id'],d['summary'],d['timestamp']))
else:print(outcome(s,a.customer,a.issue,a.status,a.evidence))
