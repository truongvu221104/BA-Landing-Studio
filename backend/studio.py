"""Local screen assets, portable project and Word rendering."""
import io,json,hashlib,re,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFont
from docx.shared import Inches,Pt
from docx.oxml import OxmlElement
from docx.enum.section import WD_ORIENT
from backend.paths import PROJECT_ROOT
from backend.storage import HOME as ROOT, safe, atomic
def digest(b):return hashlib.sha256(b).hexdigest()
def path(h):
    if not re.fullmatch('[a-f0-9]{64}',h):raise ValueError('Mã ảnh không hợp lệ')
    return safe(ROOT/(h+'.png'))
def upload(b):
    if len(b)>16000000:raise ValueError('Ảnh tối đa 16 MB')
    im=Image.open(io.BytesIO(b),formats=['JPEG','PNG','WEBP'])
    if im.width*im.height>24000000:raise ValueError('Tối đa 24 triệu pixel. Hãy chia nhỏ ảnh.')
    im=ImageOps.exif_transpose(im).convert('RGBA')
    im.info.clear()
    out=io.BytesIO()
    im.save(out,'PNG')
    b=out.getvalue()
    h=digest(b)
    ROOT.mkdir(exist_ok=True,parents=True)
    atomic(path(h),b)
    return h
def embedded_path(h):
    return path(h).with_suffix('.image')

def embedded_hashes(d):
    return {x['hash'] for sheet in d.get('sheets',[]) for x in sheet.get('embedded',[]) if 'hash' in x}

def store_embedded(raw):
    with Image.open(io.BytesIO(raw),formats=['JPEG','PNG','WEBP']) as im:
        if im.width*im.height>24000000:raise ValueError('Ảnh vượt 24 triệu pixel')
        im.verify()
    h=digest(raw)
    ROOT.mkdir(exist_ok=True,parents=True)
    target=embedded_path(h)
    if not target.exists():atomic(safe(target),raw)
    return h

def embedded_asset(h,small):
    file=embedded_path(h)
    with Image.open(file,formats=['JPEG','PNG','WEBP']) as im:
        if not small:return file.read_bytes(),Image.MIME[im.format]
        im.thumbnail((160,100))
        buf=io.BytesIO()
        im.save(buf,'PNG')
        return buf.getvalue(),'image/png'

def images(d):
    for s in d.get('screens',[]):
        for a in s['pics']:
            yield a['hash']
            yield from a['history']
def pack(d):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('project.json',json.dumps(d,ensure_ascii=False))
        total=0
        for h in embedded_hashes(d):
            file=embedded_path(h)
            if not file.is_file():raise ValueError('Thiếu ảnh nhúng Excel. Hãy mở ZIP gốc.')
            total+=file.stat().st_size
            if total>99000000:raise ValueError('Ảnh Excel vượt giới hạn gói ZIP')
            z.write(file,'excel/'+h,compress_type=zipfile.ZIP_STORED)
        for h in set(images(d)):z.write(path(h),'images/'+h+'.png')
    if total+sum(path(h).stat().st_size for h in set(images(d)))+len(json.dumps(d).encode())>240000000:raise ValueError('Dữ liệu giải nén vượt 240 MB')
    if out.tell()>99000000:raise ValueError('Gói vượt 99 MB, giảm số ảnh hoặc phiên bản.')
    return out.getvalue()
def unpack(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        if sum(i.file_size for i in z.infolist())>240000000:raise ValueError('Dữ liệu giải nén quá lớn')
        d=json.loads(z.read('project.json'))
        for h in embedded_hashes(d):
            embedded_path(h)
            raw=z.read('excel/'+h)
            if digest(raw)!=h:raise ValueError('Ảnh Excel đã thay đổi')
            store_embedded(raw)
        for h in set(images(d)):
            p=path(h)
            raw=z.read('images/'+h+'.png')
            if digest(raw)!=h:raise ValueError('Ảnh bị thay đổi')
            im=Image.open(io.BytesIO(raw),formats=['PNG'])
            if im.width*im.height>24000000:raise ValueError('Ảnh quá lớn')
            im.verify()
            ROOT.mkdir(exist_ok=True,parents=True)
            atomic(p,raw)
        return d
def problems(d):
    errors=[]
    uids={f['uid'] for f in d['features'] if f['status']!='NOT_APPLICABLE' and 'uid' in f}
    for s in d.get('screens',[]):
        if s.get('skip'):continue
        name=s['name'] or 'Giao diện chưa đặt tên'
        if not s['name'].strip() or not s['rows'] or any(not r['cells'][0].strip() or not r['cells'][6].strip() for r in s['rows']):errors.append(name+' • Thiếu tên hoặc mô tả')
        if set(s['links'])-uids:errors.append(name+' • Liên kết US ngoài phạm vi')
        if any(not q['answer'].strip() for q in s['questions']):errors.append(name+' • Còn câu hỏi')
        if any(not path(a['hash']).exists() for a in s['pics']):errors.append(name+' • Thiếu ảnh, hãy mở ZIP')
        if not s["pics"] and not s['note'].strip():errors.append(name+' • Cần ảnh hoặc ghi chú lý do')
        if any(r.get('pending') for r in s['rows']):errors.append(name+' • Cần kiểm tra dòng')
        if s.get('stamp')!=signature(s,d):errors.append(name+' • Chưa duyệt hoặc có thay đổi')
    return errors
def signature(s,d):
    fs=[{k:f.get(k) for k in ('uid','name','config','rules','ac','generated','fields','vh','goal','ui')} for f in d['features'] if f.get('uid') in s['links']]
    obj=[{k:v for k,v in s.items() if k!='stamp'},fs,d['meta'],d['issues'],d['tables']]
    return digest(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode())
def annotated(s,a):
    im=Image.open(path(a['hash'])).convert('RGB')
    draw=ImageDraw.Draw(im)
    w,h=im.size
    t=max(12,w//45)
    try:font=ImageFont.truetype('arial.ttf',t)
    except OSError:font=ImageFont.load_default(size=t)
    for i,r in enumerate(s['rows'],1):
        if a['id'] not in r['boxes']:continue
        x,y,X,Y=[round(v*n/1000) for v,n in zip(r['boxes'][a['id']],[w,h,w,h])]
        draw.rectangle((x,y,X,Y),outline='#de303b',width=max(2,t//7))
        draw.rectangle((x,y,x+2*t,y+t*1.4),fill='#de303b')
        draw.text((x+t,y+t*.7),str(i),fill='white',font=font,anchor='mm')
    out=io.BytesIO()
    im.save(out,'PNG')
    out.seek(0)
    return out,w,h
def append(doc,d,fs):
    rendered={}
    for i,s in enumerate((s for s in d.get('screens',[]) if not s.get('skip')),1):
        doc.add_heading('UI_%03d · '%i+s['name'],1).paragraph_format.page_break_before=True
        doc.add_paragraph(s['kind']+'   /   '+', '.join('US_%03d'%j for j,f in enumerate(fs,1) if f.get('uid') in s['links']))
        if s['note']:doc.add_paragraph(s['note'])
        for a in s['pics']:
            doc.add_heading(a['platform']+' · '+a['state'],2)
            if path(a['hash']).exists():
                key=(a['hash'],tuple(tuple(r['boxes'].get(a['id'],[])) for r in s['rows']))
                if key not in rendered:
                    if len(rendered)>=4:rendered.clear()
                    rendered[key]=annotated(s,a)
                buf,w,h=rendered[key]
                buf.seek(0)
                doc.add_picture(buf,width=Inches(min(5.85,7*h**-1*w)))
                doc.add_paragraph(f"UI_{i:03} • {s['name']} • {a['platform']} • {a['state']}",style='Caption')
            else:doc.add_paragraph('Thiếu ảnh')
        if s['diff']:doc.add_paragraph(s['diff'])
        keys=[0,1,2,3,4,5,6,7] if s['wide'] else [0,1,3,7,6]
        table=doc.add_table(rows=0,cols=len(keys));table.style='Table Grid'
        widths=[.48,1.00,.55,.65,.46,.58,.63,1.57] if s['wide'] else [.48,1.15,.85,2.62,.8]
        table.autofit=False
        for col,size in zip(table.columns,widths):col.width=Inches(size)
        for row in [['STT','Tên trường','Loại','Định dạng','Độ dài','Mặc định','Tham chiếu','Mô tả']]+[[str(j)]+r['cells'] for j,r in enumerate(s['rows'],1)]:
            tr=table.add_row()
            if row[0]=='STT':tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
            if max(map(len,row))<500:tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for cell,k,size in zip(tr.cells,keys,widths):
                cell.width=Inches(size)
                cell.text=row[k]
                cell.paragraphs[0].runs[0].font.size=Pt(8)
        for q in s['questions']:doc.add_paragraph(q['text']+' — '+(q['answer'] or 'Chờ VH'))
