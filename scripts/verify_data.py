#!/usr/bin/env python3
"""Validate exact bytes, license, metadata and coverage using local data only."""
from pathlib import Path
import json, hashlib, argparse, re
ROOT=Path(__file__).resolve().parents[1]
def catalog():
 return json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))['catalog']
def read_record(r):
 if r['status']!='available':raise ValueError(f"{r['id']}: {r['reason']}")
 p=ROOT/r['path'];b=p.read_bytes()
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],f'{p}: hash mismatch'
 j=json.loads(b)
 for field,expected in [('title',r['title']),('license',r['license']),('versionTitle',r['edition']),('language','he')]:
  assert j.get(field)==expected,f'{p}: {field} mismatch'
 assert j['sectionNames']==['Daf','Line'],f'{p}: unexpected schema'
 t=j['text']
 assert isinstance(t,list) and len(t)==r['array_length'] and all(isinstance(side,list) and all(isinstance(x,str) for x in side) for side in t)
 assert all(set(re.findall(r'</?([A-Za-z0-9]+)(?:\s[^>]*)?>',s)) <= {'b','small','big'} for side in t for s in side)
 found=[i for i,v in enumerate(t) if any(s.strip() for s in v)]
 assert (min(found),max(found),len(found))==(r['first_nonempty_index'],r['last_nonempty_index'],r['nonempty_sides'])
 assert sorted(set(range(min(found),max(found)+1))-set(found))==r['missing_indices']
 assert set(r.get('expected_blank_indices',[]))<=set(r['missing_indices'])
 assert sum(map(len,t))==r['segments']
 return j
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--json',type=Path);args=ap.parse_args()
 c=catalog();assert len(c)==40 and [x['order'] for x in c]==list(range(1,41))
 result=[]
 for r in c:
  if r['status']=='available':
   read_record(r);result.append({'id':r['id'],'status':'PASS','source_sides':r['nonempty_sides'],'missing_indices':r['missing_indices'],'expected_blank_indices':r.get('expected_blank_indices',[]),'sha256':r['sha256']})
  else:result.append({'id':r['id'],'status':'EXCLUDED','reason':r['reason']})
 assert {x.relative_to(ROOT).as_posix() for x in (ROOT/'data').rglob('source.json')}=={r['path'] for r in c if r['status']=='available'},'unexpected or missing data paths'
 report={'verified_files':sum(x['status']=='PASS' for x in result),'excluded':sum(x['status']=='EXCLUDED' for x in result),'source_sides':sum(x.get('source_sides',0) for x in result),'records':result}
 print(json.dumps(report,ensure_ascii=False,indent=2))
 if args.json:
  args.json.parent.mkdir(parents=True,exist_ok=True);args.json.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
