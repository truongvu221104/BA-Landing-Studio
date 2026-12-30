"""Synthetic Order to Word to reusable criteria. Network models and Lark edit simulated."""
import io,json,os,tempfile
from pathlib import Path
from unittest.mock import patch
from openpyxl import Workbook
from docx import Document
from PIL import Image

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    os.environ['BA_HOME']=str(root/'BA1')
    from backend import storage,studio
    from backend.app import analyze,ai,word,vision
    from backend.configuration import active
    from backend.document_generator import generate
    from backend.shared import Service,pack64
    a=Service(storage.HOME)
    b=Service(root/'BA2')
    opts=dict(path=str(root/'team'),name='QA',startup=True)
    a.request(dict(op='init',**opts))
    w=Workbook()
    for row in [['Tên Landing','Test'],['Nền tảng','PC'],['Bắt đầu sự kiện','01/01/2026'],['Kết thúc sự kiện','31/01/2026'],['Điểm danh 7 ngày']]:
        w.active.append(row)
    buf=io.BytesIO()
    w.save(buf)
    order=buf.getvalue()
    d=analyze(order,'qa.xlsx')
    f=next(f for f in d['features'] if f['key']==8)
    def reply(obj):
        return io.StringIO(json.dumps(dict(choices=[dict(message=dict(content=json.dumps(obj)))],usage=dict(total_tokens=2,prompt_tokens=1,completion_tokens=1))))
    with patch.dict(os.environ,OPENAI_API_KEY='test'),patch('urllib.request.urlopen',return_value=reply(dict(features=[dict(key=8,name=f['name'],source='S1!5',rules='',ac='',question='Cần đăng nhập?')]))):
        ai(d)
    assert any(q['label']=='Cần đăng nhập?' for q in f['fields'])
    for other in d['features']:
        if other!=f:other['status']='NOT_APPLICABLE'
    for q in active(f):
        q.update(state='ba',value='7' if q['type']=='number' else (q['options'] or ['Có'])[0])
    for q in d['issues']:q['answer']='QA'
    for x in d['meta'].values():x['value']=x['value'] or 'QA'
    g=generate(f)
    f.update(status='CONFIRMED',actor='QA',approved=g.pop('approved'),generated=g)
    img=io.BytesIO()
    Image.new('RGB',(300,300),'white').save(img,'PNG')
    pic=dict(id='p',hash=studio.upload(img.getvalue()),history=[],platform='PC',state='QA')
    row=dict(cells=['Điểm danh','Nút','','','','','Ghi nhận điểm danh'],boxes={})
    with patch.dict(os.environ,OPENAI_API_KEY='test'),patch('urllib.request.urlopen',return_value=reply(dict(rows=[row],questions=[]))):
        result=vision.analyze(dict(images=[pic],context=['QA']))
    s=dict(name='QA',links=[f['uid']],kind='Page',note='',diff='',wide=True,pics=[pic],rows=result['rows'],questions=[])
    d['screens']=[s]
    s['stamp']=studio.signature(s,d)
    raw=word(d,True)
    doc=Document(io.BytesIO(raw))
    assert len(doc.inline_shapes)==1
    doc.add_paragraph('BR99 Điểm danh liên tiếp 7 ngày')
    out=io.BytesIO()
    doc.save(out)
    meta=dict(project='QA',title='Test',version='2',contributor='QA',landing='Game')
    review=a.request(dict(op='import',initial=pack64(raw),doc=pack64(out.getvalue()),meta=meta))
    assert any('BR99' in x['after'] for x in review['diffs'])
    assert any(x['images'] for x in review['blocks'])
    item=review['items'][-1]
    with patch.dict(os.environ,OPENAI_API_KEY='test'),patch('urllib.request.urlopen',return_value=reply(dict(items=[item]))):
        review=a.request(dict(op='ai',id=review['id'],selected=[item['at']]))
    item=review['items'][-1]
    assert item['origin']=='AI'
    item['decision']='accept'
    a.request(dict(op='contribute',id=review['id'],base=1,library=review['library'],items=[item]))
    a.request(dict(op='send',id=a.state()['queue'][0]['id']))
    row=a.request(dict(op='inbox'))[0]
    for op in ['approve','publish']:a.request(dict(op=op,version=1,hash=row['hash']))
    b.request(dict(op='connect',**opts))
    with patch.object(storage,'HOME',b.home):new=analyze(order,'next.xlsx')
    assert any(q['label']==item['question'] for f in new['features'] for q in f['fields'])
    print('PASS XLSX, mock analysis, validation, confirmation, mock vision, final Word, simulated Lark edit, extraction, publication, peer reuse')
