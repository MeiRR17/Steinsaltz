#!/usr/bin/env python3
"""Offline, searchable Hebrew PDF generation from verified snapshot files."""
import argparse, collections, hashlib, html, json, os, re, tempfile, unicodedata
from pathlib import Path
import fitz
from verify_data import ROOT,catalog,read_record
STYLES={
 'classic': {'label':'קלאסי - שני טורים','font':'LiberationSerif','size':12,'leading':1.34,'cols':2,'margin':40,'accent':(0.14,0.23,0.32),'small':.92},
 'reader': {'label':'קריאה מרווחת - טור אחד','font':'LiberationSerif','size':14,'leading':1.5,'cols':1,'margin':52,'accent':(0.29,0.24,0.16),'small':.94},
 'compact': {'label':'קומפקטי - שני טורים','font':'LiberationSans','size':10.5,'leading':1.28,'cols':2,'margin':36,'accent':(0.12,0.30,0.29),'small':.93}
}
W,H=595.28,841.89
PAGE=fitz.Rect(0,0,W,H)
ARCHIVE=fitz.Archive(str(ROOT/'fonts'))
def gem(n):
 h=''
 for v,c in [(400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ')]:
  while n>=v:h+=c;n-=v
 if n in (15,16):return h+('טו' if n==15 else 'טז')
 for v,c in [(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')]:
  while n>=v:h+=c;n-=v
 return h
def daf(i):return gem(i//2+1)+' ע״'+('א' if i%2==0 else 'ב')
def normalized(text):
 # Canonical decomposition equates Hebrew presentation forms with letters + niqqud.
 # PDF extraction may mirror bracket direction or omit invisible format marks.
 text=unicodedata.normalize('NFD',text)
 return collections.Counter('[' if c in '[]' else '(' if c in '()' else c for c in text if not c.isspace() and unicodedata.category(c)!='Cf')
def raw(text):return html.unescape(re.sub(r'<[^>]+>','',text))
def render(record, style_id, dest, limit=None):
 j=read_record(record);t=j['text'];st=STYLES[style_id];name=record['hebrew'];font=st['font']
 css=f"""@font-face{{font-family:Book;src:url({font}-Regular.ttf)}} @font-face{{font-family:Book;src:url({font}-Bold.ttf);font-weight:bold}} body{{font-family:Book;font-size:{st['size']}pt;direction:rtl;text-align:left;line-height:{st['leading']};margin:0;}}p{{margin:0 0 5pt;direction:rtl;text-align:left;}}b{{font-weight:bold;}}small{{font-size:{st['small']}em;}}big{{font-size:1.05em;font-weight:bold;}}"""
 def story(markup,extra=''):return fitz.Story('<body dir="rtl">'+markup+'</body>',user_css=css+extra,archive=ARCHIVE)
 def box(device,markup,rect,extra=''):
  s=story(markup,extra);more,_=s.place(rect);s.draw(device)
  if more:raise RuntimeError('header/cover overflow')
 m=st['margin'];g=15
 body=fitz.Rect(m,70,W-m,790)
 if st['cols']==2:
  columns=[fitz.Rect((W+g)/2,70,W-m,790),fitz.Rect(m,70,(W-g)/2,790)]
 else:columns=[body]
 indices=list(range(record['first_nonempty_index'],record['last_nonempty_index']+1))
 if limit is not None:
  if limit<1:raise ValueError('preview sides must be positive')
  indices=indices[:limit]
 dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
  temp=Path(tmp)/'layout.pdf';w=fitz.DocumentWriter(str(temp))
  device=w.begin_page(PAGE)
  range_label=f'מדף {daf(indices[0])} עד דף {daf(indices[-1])}'
  preview='דוגמת עימוד · ' if limit is not None else ''
  cover_css='p{font-size:13pt;line-height:1.45;margin:0 0 12pt}.eyebrow{font-size:15pt;color:#38516b;font-weight:bold}.main{font-size:43pt;font-weight:bold;line-height:1.1;color:#142a3b;margin-bottom:10pt}.sub{font-size:23pt;font-weight:bold;color:#142a3b;margin-bottom:22pt}.detail{font-size:15pt;color:#344860}.note{font-size:12pt;color:#444;margin-bottom:9pt}'
  box(device,f'<p class="eyebrow">תלמוד בבלי · {preview}{st["label"]}</p><p class="main">מסכת {name}</p><p class="sub">ביאור הרב עדין אבן ישראל שטיינזלץ</p><p class="detail">{range_label}</p><p class="detail">{sum(i not in record["missing_indices"] for i in indices)} עמודי מקור זמינים</p>',fitz.Rect(58,148,537,433),cover_css)
  expected_blank_set=set(record.get('expected_blank_indices',[]))
  expected_blank=[daf(i) for i in indices if i in expected_blank_set]
  missing=[daf(i) for i in indices if i in record['missing_indices'] and i not in expected_blank_set]
  note='<p class="note"><b>הערת שלמות:</b> '+', '.join(missing)+' חסר במקור; מסומן במפורש.</p>' if missing else ''
  if expected_blank:note+='<p class="note"><b>עמוד ללא גמרא:</b> '+', '.join(expected_blank)+' מכיל תוספות בדף המודפס ולא גמרא; אין ביאור גמרא להצגה.</p>'
  box(device,'<p class="note"><b>מקור:</b> ספריא, מהדורת ויליאם דיוידסון בעברית מתוך מהדורת מתנאל בהוצאת קורן ירושלים.</p><p class="note"><b>רישיון:</b> CC BY-NC. שימוש לא מסחרי בלבד. הטקסט נשמר, ועימודו הותאם ל־PDF. לשון הגמרא מודגשת לפי המקור.</p>'+note+'<p class="note">ניווט מהיר באמצעות סימניות הקובץ.</p>',fitz.Rect(58,473,537,720),cover_css)
  box(device,'<p>ספריא · מקור הטקסט והרישיון</p>',fitz.Rect(58,728,537,780),'p{font-size:12pt;color:#38516b;}')
  w.end_page();pn=1;pages={};toc=[[1,'שער',1]]
  for i in indices:
   start=pn+1;sections=t[i];missing_side=i in record['missing_indices']
   if missing_side:
    markup=('<p>בעמוד זה אין גמרא בדף המודפס (העמוד מוקדש לתוספות). אין ביאור גמרא להצגה.</p>' if i in expected_blank_set else '<p>עמוד זה חסר בקובץ המקור. לא נוסף טקסט חלופי.</p>')
   else:markup=''.join('<p>'+s+'</p>' for s in sections if s.strip())
   s=story(markup);more=1;part=0
   while more:
    part+=1;pn+=1
    if part>10:raise RuntimeError('unexpected overflow')
    device=w.begin_page(PAGE)
    box(device,'<p><b>מסכת '+name+' · '+daf(i)+'</b>'+(' · המשך' if part>1 else '')+'</p>',fitz.Rect(m,28,W-m,63),'p{font-size:15pt;color:#243b52;margin:0;}')
    for col in columns:
     if more:more,_=s.place(col);s.draw(device)
    w.end_page()
   pages[i]=(start,pn)
   if i==indices[0] or i%2==0:toc.append([1,'דף '+gem(i//2+1),start])
   toc.append([2,daf(i),start])
  w.close()
  doc=fitz.open(temp);assert len(doc)==pn
  clip=fitz.Rect(m-1,68,W-m+1,792)
  for i,(start,end) in pages.items():
   if i in record['missing_indices']:continue
   expected=normalized(' '.join(raw(x) for x in t[i]))
   actual=normalized(''.join(doc[p].get_text(clip=clip) for p in range(start-1,end)))
   if actual!=expected:raise RuntimeError(f'{record["id"]} {daf(i)}: visible character coverage mismatch; missing={sum((expected-actual).values())}; extra={sum((actual-expected).values())}; publication blocked')
  for k,p in enumerate(doc):
   if k==0:
    p.draw_rect(fitz.Rect(0,0,W,12),color=None,fill=st['accent']);p.draw_line((58,445),(537,445),color=(.7,.75,.8),width=.7)
    p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(58,728,537,770),'uri':'https://www.sefaria.org/'+record['title'].replace(' ','_')+'?tab=versions'})
   else:
    p.draw_line((m,58),(W-m,58),color=(.72,.77,.81),width=.65)
    p.draw_line((m,800),(W-m,800),color=(.8,.83,.85),width=.55)
    num=str(k+1);p.insert_text((W/2-fitz.get_text_length(num,fontname='helv',fontsize=9)/2,819),num,fontname='helv',fontsize=9,color=(.32,.38,.42))
  doc.set_toc(toc);doc.set_metadata({'title':'מסכת '+name+' - ביאור שטיינזלץ','author':'הרב עדין אבן ישראל שטיינזלץ','subject':j['versionTitle']+'; CC BY-NC; '+st['label'],'creator':'Steinsaltz offline PDF builder'})
  doc.subset_fonts()
  final=Path(tmp)/'verified.pdf';doc.save(final,garbage=4,deflate=True);doc.close()
  check=fitz.open(final)
  assert len(check)==pn and len([x for x in check.get_toc() if x[0]==2])==len(indices)
  for i,(start,end) in pages.items():
   if i in record['missing_indices']:continue
   actual=normalized(''.join(check[p].get_text(clip=clip) for p in range(start-1,end)))
   if actual!=normalized(' '.join(raw(x) for x in t[i])):raise RuntimeError('post-save validation failed: '+daf(i))
  check.close();os.replace(final,dest)
 return {'id':record['id'],'style':style_id,'preview':limit is not None,'source_sides':len(indices)-len(missing)-len(expected_blank),'missing_sides':missing,'expected_blank_sides':expected_blank,'pdf_pages':pn,'first':daf(indices[0]),'last':daf(indices[-1]),'path':str(dest),'file_bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'visible_character_coverage':'PASS','bookmark_coverage':'PASS'}
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--book',required=True,help='catalog ID (e.g. Shabbat) or all')
 ap.add_argument('--style',choices=STYLES,required=True)
 ap.add_argument('--preview-sides',type=int,help='first N source sides; absent means full book')
 ap.add_argument('--output-dir',type=Path,default=ROOT/'build')
 ap.add_argument('--report',type=Path)
 args=ap.parse_args()
 c=catalog()
 if args.book.lower()=='all':books=[r for r in c if r['status']=='available']
 else:
  books=[r for r in c if args.book.lower() in (r['id'].lower(),r['hebrew'])]
  if not books:ap.error('unknown book')
 result=[]
 for r in books:
  prefix='preview' if args.preview_sides is not None else 'full'
  dest=args.output_dir/r['seder']/r['id']/f'{r["id"]}-{args.style}-{prefix}.pdf'
  v=render(r,args.style,dest,args.preview_sides);result.append(v);print(json.dumps(v,ensure_ascii=False),flush=True)
 if args.report:
  args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
