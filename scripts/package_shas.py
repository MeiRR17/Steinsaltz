#!/usr/bin/env python3
"""Verify complete licensed classic-build report and create a portable archive."""
import argparse,hashlib,json,os,tempfile,zipfile
from pathlib import Path
import fitz
from verify_data import ROOT,catalog
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--report',type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True)
 ap.add_argument('--style',choices=['classic','reader','compact'],default='classic')
 ap.add_argument('--summary',type=Path,required=True)
 a=ap.parse_args()
 rows=json.loads(a.report.read_text());available=[r for r in catalog() if r['status']=='available']
 assert [r['id'] for r in rows]==[r['id'] for r in available]
 files=[]
 for r,source in zip(rows,available):
  p=Path(r['path'])
  assert r['style']==a.style and not r['preview'] and not r['missing_sides']
  assert r['source_sides']==source['nonempty_sides']
  assert r['visible_character_coverage']==r['bookmark_coverage']=='PASS'
  assert p.name==f'{source["id"]}-{a.style}-full.pdf'
  assert p.is_file() and p.stat().st_size==r['file_bytes'] and digest(p)==r['sha256']
  with fitz.open(p) as doc:
   assert len(doc)==r['pdf_pages']
   assert sum(x[0]==2 for x in doc.get_toc())==r['source_sides']+len(r.get('expected_blank_sides',[]))
  files.append((p,source['seder']+'/'+p.name))
 summary={'style':a.style,'tractates':len(rows),'source_sides':sum(r['source_sides'] for r in rows),'pdf_pages':sum(r['pdf_pages'] for r in rows),'pdf_bytes':sum(r['file_bytes'] for r in rows),'expected_blank_sides':[{r['id']:r.get('expected_blank_sides',[])} for r in rows if r.get('expected_blank_sides')],'unexplained_missing_sides':sum(len(r['missing_sides']) for r in rows),'excluded':[{'id':r['id'],'reason':r['reason']} for r in catalog() if r['status']!='available']}
 a.output.parent.mkdir(parents=True,exist_ok=True)
 # PDFs already contain compressed content; use ordinary ZIP for portable offline reading.
 with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
  p=Path(tmp)/'release.zip'
  with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
   for file,member in files:z.write(file,member)
   z.write(ROOT/'RIGHTS.md','RIGHTS.md')
   z.write(ROOT/'manifest.json','source-manifest.json')
   z.write(a.report,'build-report.json')
   z.write(ROOT/'docs/DafYomi-source-audit.md','DafYomi-source-audit.md')
   z.writestr('SHA256SUMS.txt',''.join(f'{digest(file)}  {member}\n' for file,member in files))
   z.writestr('SUMMARY.json',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
  with zipfile.ZipFile(p) as z:
   assert z.testzip() is None
   assert len([n for n in z.namelist() if n.endswith('.pdf')])==len(files)
   for file,member in files:
    h=hashlib.sha256(z.read(member)).hexdigest();assert h==digest(file)
  os.replace(p,a.output)
 summary['archive']={'file':a.output.name,'bytes':a.output.stat().st_size,'sha256':digest(a.output),'verified_members':len(files)}
 a.summary.parent.mkdir(parents=True,exist_ok=True)
 a.summary.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
