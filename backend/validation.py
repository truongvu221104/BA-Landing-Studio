from copy import deepcopy
from datetime import date,time
from backend.configuration import active,answer

def problems(f):
    errors=[]
    values={}
    for q in active(f):
        v=answer(q)
        if q['state']=='na' and 'package' in q:
            errors.append('Cần xác nhận số lượt • '+q['label'])
        elif q['state'] in ('waiting','conflict') or not v:
            errors.append('Chưa chốt • '+q['label'])
        elif q['state']=='na':
            continue
        elif q['type'] in ('date','time','dateRange','timeRange'):
            try:
                parse=date.fromisoformat if q['type'].startswith('date') else time.fromisoformat
                parts=[parse(s) for s in v.split(' / ')]
                if len(parts)!=(2 if q['type'].endswith('Range') else 1) or parts[0]>parts[-1]:raise ValueError()
            except (TypeError,ValueError):errors.append('Sai ngày giờ • '+q['label'])
        elif q['type'] in ('repeat','table') and any(not c.strip() for row in v.splitlines() for c in row.split('|')):
            errors.append('Thiếu nội dung dòng • '+q['label'])
        elif (q['type']=='number' or 'package' in q) and (not v.isdecimal() or len(v)>4300 or not int(v)):
            errors.append('Cần số nguyên dương • '+q['label'])
        else:
            values[q['id']]=v
    if all(values.get(k,'').isdecimal() for k in ('days','window')) and int(values['days'])>int(values['window']):
        errors.append('Số ngày cần đạt vượt thời hạn tham gia.')
    if values.get('period')=='Toàn sự kiện' and values.get('reset')=='Đầu ngày':
        errors.append('Cộng dồn toàn sự kiện mâu thuẫn với đặt lại đầu ngày.')
    if values.get('turn')=='Một lượt' and values.get('short')=='Dùng số lượt còn lại':
        errors.append('Không thể dùng lượt còn lại khi thiếu một lượt.')
    return errors

def project_errors(d):
    errors=[]
    packages={r[0]:r for t in d['tables'] if t['title']=='Gói nạp' for r in t['rows']}
    for f in d['features']:
        if f['status']=='NOT_APPLICABLE' or 'fields' not in f:continue
        errors.extend(f['name']+' • '+e for e in problems(f))
        if not f.get('generated') or f.get('approved')!=snapshot(f):
            errors.append('Cần duyệt lại cấu hình • '+f['name'])
        for q in active(f):
            if 'package' in q and (packages.get(q['package'],[None])[-1]!=answer(q) or q['label']!=packages[q['package']][1]+' · số lượt'):
                errors.append('Bảng gói nạp chưa khớp • '+q['label'])
    return errors

def snapshot(f):
    return [f['name'],f.get('vh',''),deepcopy(list(active(f)))]
