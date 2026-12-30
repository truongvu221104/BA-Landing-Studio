from pathlib import Path
import pymupdf as pdf
from docx import Document
from PIL import Image,ImageDraw
import json,os
art=Path(os.getenv('BA_QA_OUTPUT',Path(__file__).resolve().parents[1]/'artifacts'/'v0.3.2'))
stats={}
for path in (art/'documents').glob('*.docx'):
 if path.name.startswith('~'):continue
 doc=Document(path)
 assert path.with_suffix('.pdf').stat().st_mtime>=path.stat().st_mtime
 folder=art/'screenshots'/'pages'/path.stem
 folder.mkdir(exist_ok=True,parents=True)
 out=pdf.open(path.with_suffix('.pdf'))
 text='\n'.join(p.text for p in doc.paragraphs)
 assert all(x in text for x in ['Tổng quan','User Story','Acceptance Criteria','Business Rules','Nhật ký làm rõ'])
 if path.stem.endswith(('-draft','-final')):
  assert len(doc.inline_shapes)==1 and 'UI_001' in text
  assert ('ĐÃ DUYỆT' in doc.sections[0].header.paragraphs[0].text)==path.stem.endswith('-final')
  assert any('Nút QA' in c.text for t in doc.tables for r in t.rows for c in r.cells)
  if 'final' in path.stem:
   assert 'QA giả lập' in doc.tables[0].cell(1,3).text
   assert 'Chờ xác nhận' not in ''.join(p.get_text() for p in out)
 sheet=Image.new('RGB',(900,235*((len(out)+5)//6)),'#dde4eb')
 draw=ImageDraw.Draw(sheet);blank=[];outside=[]
 for idx,p in enumerate(out):
  if len(p.get_text().strip().splitlines())<2 and not p.get_images():blank.append(idx+1)
  if any(x<0 or y<0 or right>p.rect.width+1 or bottom>p.rect.height+1 for x,y,right,bottom,*_ in p.get_text('blocks')):outside.append(idx+1)
  p.get_pixmap(matrix=pdf.Matrix(1.25,1.25)).save(folder/f'{idx+1:03}.png')
  pix=p.get_pixmap(matrix=pdf.Matrix(.23,.23))
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  pos=(150*(idx%6),235*(idx//6));sheet.paste(im,pos);draw.text((pos[0],pos[1]+202),str(idx+1),fill='black')
 sheet.save(art/'screenshots'/(path.stem+'-pages.png'))
 stats[path.name]=[len(out),len(doc.tables),len(doc.inline_shapes),blank,outside]
 print(path.name,stats[path.name],flush=True)
(art/'test-results'/'documents.json').write_text(json.dumps(stats,indent=1))
assert len(stats)>=15 and not any(r[3] or r[4] for r in stats.values())
