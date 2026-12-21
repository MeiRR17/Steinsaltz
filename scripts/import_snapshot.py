#!/usr/bin/env python3
"""Optional acquisition command only. PDF generation never uses the network."""
import argparse, hashlib, json, pathlib, subprocess, concurrent.futures, os, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
def get(record):
 p=ROOT/record['path']
 def valid(b):
  if hashlib.sha256(b).hexdigest()!=record['sha256'] or len(b)!=record['bytes']:return False
  j=json.loads(b)
  return j.get('versionTitle')==record['edition'] and j.get('license')==record['license'] and j.get('title')==record['title']
 if p.exists():
  if valid(p.read_bytes()):return record['id']+' already verified'
  raise ValueError(f'{p}: existing file differs; refusing overwrite')
 for tries in range(3):
  try:
   b=subprocess.check_output(['curl','--fail','--silent','--show-error','--location','--max-time','180',record['source_url']])
   if not valid(b):raise ValueError(record['id']+': source changed or license mismatch')
   p.parent.mkdir(parents=True,exist_ok=True)
   tmp=p.with_suffix('.tmp');tmp.write_bytes(b);os.replace(tmp,p)
   return record['id']+' acquired and verified'
  except Exception:
   if tries==2:raise
   time.sleep(2)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
 r=[x for x in json.loads((ROOT/'manifest.json').read_text())['catalog'] if x['status']=='available']
 with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
  for result in pool.map(get,r):print(result,flush=True)
 print(f'{len(r)} verified source files',flush=True)
if __name__=='__main__':main()
