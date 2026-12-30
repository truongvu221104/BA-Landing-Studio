"""Deterministic publishing checks and separate advisory findings."""
import re
from decimal import Decimal, InvalidOperation
from backend.configuration import active,answer

def amount(label):
    match=re.search(r'(\d+(?:[.,]\d{3})*)\s*OnG\b',label,re.I)
    return re.sub(r'[.,]','',match[1]).lstrip('0') or '0' if match else label.strip().casefold()

def blockers(d):
    errors=[]
    seen={}
    for table in d['tables']:
        last=None
        for row in table['rows']:
            if table['title']=='Mốc VIP':
                code=row[1].strip()
                if not code.isdecimal() or not code.strip('0'):
                    errors.append('Mốc VIP không hợp lệ • '+row[0])
                if table.get('ascending') and len(row)>2:
                    try:
                        value=Decimal(row[2].strip())
                        if not value.is_finite() or value<0:raise InvalidOperation
                        if last is not None and value<=last:errors.append('Điều kiện VIP phải tăng dần • '+row[0])
                        last=value
                    except InvalidOperation:errors.append('Điều kiện mốc VIP không hợp lệ • '+row[0])
            if table['title']=='Gói nạp' and len(row)==4:
                name=amount(row[1])
                if seen.setdefault(name,row[3].strip())!=row[3].strip():
                    errors.append('Trùng mệnh giá nhưng khác lượt • '+row[0])
                if not row[3].strip().isdecimal() or not row[3].strip().strip('0'):
                    errors.append('Số lượt phải là số nguyên dương • '+row[0])
    for f in d['features']:
        if f['status']=='NOT_APPLICABLE':continue
        g=f.get('generated',{})
        if 'sourceIds' in g:
            from backend.document_generator import generate
            try:
                expected=generate(f)
                if any(expected[k]!=g.get(k) for k in ['sourceIds','ac','rules','ui','flow']):
                    errors.append(f['name']+' • Nội dung sinh không khớp cấu hình, cần duyệt lại.')
            except ValueError:
                errors.append(f['name']+' • Cấu hình chưa hợp lệ.')
        v={q['id']:answer(q) for q in active(f)}
        if v.get('progress')=='Liên tiếp' and not v.get('miss'):
            errors.append(f['name']+' • Cần chốt xử lý khi bỏ lỡ một ngày')
        for q in active(f):
            if 'package' not in q or not answer(q):continue
            for line in (f.get('rules','')+'\n'+f.get('ac','')).splitlines():
                for m in re.finditer(r'nạp\s+([\d.,]+ OnG)[^|\n]*?(?:cộng|nhận|—)\s*(\d+)\s*lượt',line,re.I):
                    if amount(m[1])==amount(q['label']) and m[2]!=answer(q):
                        errors.append('Lượt trong AC/BR khác quyết định • '+q['label'])
    return list(dict.fromkeys(errors))

def review(d):
    warnings=[]
    packages={amount(r[1]) for t in d['tables'] if t['title']=='Gói nạp' for r in t['rows']}
    scope=[f for f in d['features'] if f['status']!='NOT_APPLICABLE']
    sources=any(any(q['id']=='reward' and 'Lượt chơi' in answer(q) for q in active(f)) for f in scope)
    for f in scope:
        def warn(msg):warnings.append(f['name']+' • '+msg)
        v={q['id']:answer(q) for q in active(f) if q['state']!='na'}
        ac,br=(f.get(k,'').lower() for k in ('ac','rules'))
        text='\n'.join([ac,br,f.get('vh','').lower(),*v.values()]).lower()
        if re.search('tự động (cộng|nhận|trao)',text.replace('không tự động','')) and re.search('(bấm|nhấn|click) nhận',text):
            warn('Có cả tự động và bấm nhận. Kiểm tra cách nhận.')
        if v.get('claim') and not v.get('reward'):warn('Thiếu phần thưởng hoặc chưa xác định hình thức.')
        if 'giới hạn' in text.replace('không giới hạn','') and 'phần thưởng giới hạn' in text and not re.search(r'\d+',text):
            warn('Cần xác nhận số lượng quà giới hạn.')
        if 'nhiều lần' in text and 'một lần' in text:
            warn('Đối chiếu nhiều lần với giới hạn '+(v.get('frequency') or v.get('limit') or 'một lần'))
        if packages and any(amount(m) not in packages for m in re.findall(r'nạp\s+[\d.,]+ ong',ac+'\n'+br)):
            warn('Mệnh giá tham chiếu không có trong bảng Order.')
        if f['key'] in (24,25,26) and not (sources or packages or v.get('turnSource') or 'nguồn lượt' in text):
            warn('Chưa thấy nguồn lượt. Kiểm tra nhiệm vụ hoặc điều kiện cấp lượt.')
        account=v.get('account','')+' '+v.get('conditions','')
        if 'máy chủ' in account.lower() and not (v.get('serverSource') or 'nguồn máy chủ' in text):
            warn('Xác nhận nguồn máy chủ.')
        if 'nhân vật' in account.lower() and 'máy chủ' not in account.lower():
            warn('Xác nhận quan hệ nhân vật với tài khoản và máy chủ.')
        for a,b in [(ac,br),(br,ac)]:
            if re.search('không (cho |được )?nhận bù',a) and re.search('cho (phép )?nhận bù',b):
                warn('AC và BR khác nhau về nhận bù.')
    return list(dict.fromkeys(warnings))
