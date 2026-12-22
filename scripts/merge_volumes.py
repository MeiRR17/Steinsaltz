"""Offline assembly of verified tractate PDFs, retaining hierarchical bookmarks."""
import argparse,json,os,tempfile
from pathlib import Path
import fitz
from package_shas import digest
from verify_data import catalog

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    rows=json.loads(a.report.read_text())
    available=[r for r in catalog() if r['status']=='available']
    if [r['id'] for r in rows]!=[r['id'] for r in available]:
        raise ValueError('Catalog mismatch')
    groups={}
    for r,s in zip(rows,available):
        path=Path(r['path'])
        if digest(path)!=r['sha256'] or r['missing_sides']:
            raise ValueError('Source integrity failure: '+r['id'])
        groups.setdefault(s['seder'],[]).append(r)
    a.output.mkdir(parents=True,exist_ok=True)
    results=[]
    for name,items in list(groups.items())+[('All-available',[r for r in rows])]:
        dest=a.output/(name.replace(' ','-')+'-classic.pdf')
        with tempfile.TemporaryDirectory(dir=a.output) as tmp:
            target=Path(tmp)/dest.name
            toc=[]
            with fitz.open() as out:
                for r in items:
                    with fitz.open(r['path']) as src:
                        offset=len(out)
                        if len(src)!=r['pdf_pages']: raise ValueError('Page mismatch')
                        out.insert_pdf(src)
                        toc.extend([level,title,page+offset] for level,title,page in src.get_toc())
                out.set_toc(toc)
                out.set_metadata({'title':name+' — available Steinsaltz tractates','subject':'Partial Daf Yomi collection; excludes Shekalim, Kinnim, Middot'})
                out.save(target,garbage=3,deflate=True)
            with fitz.open(target) as check:
                if len(check)!=sum(r['pdf_pages'] for r in items) or check.get_toc()!=toc:
                    raise ValueError('Merged verification failed')
            os.replace(target,dest)
        results.append({'file':dest.name,'pages':sum(r['pdf_pages'] for r in items),'tractates':len(items),'bookmarks':len(toc),'sha256':digest(dest)})
        print(results[-1],flush=True)
    (a.output/'volumes.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
