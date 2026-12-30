"""Question definitions and backwards-compatible project migration."""
import re
from uuid import uuid4

GROUPS = ['Chức năng','Điều kiện','Phần thưởng','Ngoại lệ','Thông tin chưa rõ']

def field(key, group, label, choices='', kind='radio', when=None, source='Thư viện'):
    return dict(id=key, group=GROUPS[group], label=label, options=choices.split('|') if choices else [],
                type=kind, when=when, source=source, value='', other='', state='', note='')

def fields(k):
    result=[]
    def add(*args,**kwargs):
        result.append(field(*args,**kwargs))
    if k in (8,9):
        add('channel',0,'Ghi nhận hoạt động ở đâu?','Trên Landing|Trong game')
        add('days',0,'Số ngày cần đạt',kind='number')
        add('progress',1,'Cách tính tiến độ','Tích lũy|Liên tiếp|Theo ngày cố định')
        add('miss',3,'Khi bỏ lỡ một ngày','Tính lại từ đầu|Tiếp tục từ ngày hiện tại|Cho nhận bù',when=['progress','Liên tiếp'])
    elif k==16:
        add('days',0,'Số ngày nạp cần đạt',kind='number')
        add('count',1,'Nhiều giao dịch trong cùng ngày','Tối đa một ngày hợp lệ mỗi ngày|Tính theo từng giao dịch')
        add('progress',1,'Cách tính ngày nạp','Tích lũy|Liên tiếp|Theo ngày cố định')
        add('miss',3,'Ngày không nạp','Tính lại từ đầu|Cho nạp bù',when=['progress','Liên tiếp'])
    elif k in (13,14,15):
        add('payment',0,'Cách tính giao dịch','Đúng mệnh giá|Từ mệnh giá trở lên|Nạp tích lũy')
        for key,label,opts in [('period','Thời gian cộng dồn','Theo ngày|Toàn sự kiện'),('reset','Đặt lại tiến độ','Đầu ngày|Cuối sự kiện|Khi nhận quà'),('multi','Đạt nhiều mốc cùng lúc','Nhận tất cả mốc đủ điều kiện|Chỉ nhận mốc cao nhất')]:
            add(key,1,label,opts,when=['payment','Nạp tích lũy'])
        add('limit',1,'Giới hạn theo gói','Một lần mỗi ngày|Một lần trong sự kiện|Không giới hạn|Theo bảng gói nạp')
    elif k in (24,25,26):
        add('turn',0,'Số lượt mỗi lần thực hiện','Một lượt|Nhiều lượt|Cho chọn số lượt')
        add('short',3,'Khi thiếu lượt','Chặn thao tác|Dùng số lượt còn lại')
        add('stock',3,'Khi hết quà','Tạm dừng|Loại quà hết khỏi danh sách')
    elif k in (10,11,12):
        add('social',0,'Thời điểm ghi nhận','Khi bấm nút|Sau khi xác minh thành công')
        add('frequency',1,'Giới hạn ghi nhận','Một lần mỗi ngày|Một lần trong sự kiện|Không giới hạn')
    elif k in (2,4,5):
        add('account',0,'Thông tin cần chọn','Tài khoản|Máy chủ|Nhân vật','multi')
    elif k in (27,28,29):
        add('history',0,'Phạm vi lịch sử','Theo tài khoản|Theo nhân vật|Theo máy chủ')
        add('empty',3,'Khi chưa có dữ liệu','Hiện thông báo trống|Ẩn danh sách')
    elif k==23:
        add('exchange',0,'Tài nguyên sử dụng','Điểm sự kiện|Vật phẩm')
        add('stock',3,'Khi hết quà','Ẩn quà|Khóa nút đổi')
    elif k in (17,18,19,20):
        add('vip',0,'Căn cứ xét mốc','Tổng nạp|Tổng tiêu|Cấp VIP')
    else:
        add('scope',0,'Phạm vi hiển thị','Web PC|Mobile Web','multi')
    add('conditions',1,'Điều kiện tham gia','Đã đăng nhập|Đã chọn máy chủ|Đã chọn nhân vật|Đạt cấp độ','multi')
    add('level',1,'Cấp độ tối thiểu',kind='number',when=['conditions','Đạt cấp độ'])
    if 8<=k<=26 or k==0:
        add('reward',2,'Hình thức thưởng','Lượt chơi|Điểm|Giftcode|Quà ingame|Thư trong game','multi')
        add('claim',2,'Cách nhận thưởng','Tự động cộng|Người chơi bấm nhận')
    if k in (8,9,16):
        add('deadline',2,'Hạn nhận quà của từng mốc','Trong ngày đạt điều kiện|Nhận bù trong thời hạn tham gia',when=['claim','Người chơi bấm nhận'])
        add('window',2,'Thời hạn tham gia (ngày)',kind='number',when=['deadline','Nhận bù trong thời hạn tham gia'])
    add('exception',3,'Khi không đủ điều kiện','Khóa thao tác|Hiển thị thông báo|Hướng dẫn hoàn thành điều kiện')
    return result

def prepare(d):
    for key in ('issues','sheets','tables','screens','decisions'):
        d.setdefault(key,[])
        if not isinstance(d[key],list):raise ValueError('Sai dữ liệu '+key)
    d.setdefault('file','Dự án BA')
    for key in ('Bắt đầu','Kết thúc','Nền tảng'):
        if 'meta' in d:d['meta'].setdefault(key,dict(value='',source='Chưa xác định'))
    for f in d['features']:
        for key in ('ac','rules','config','ui','goal','benefit','source','actor','vh'):
            f.setdefault(key,'')
        f.setdefault('matches',[])
        f.setdefault('mode','New')
        f.setdefault('status','SUGGESTED')
        f.setdefault('key',0)
        f.setdefault('reference','')
        f.setdefault('uid',uuid4().hex)
        if 'fields' in f:
            if f['key'] in (8,9):
                for q in f['fields']:
                    for option in {'progress':['Theo ngày cố định'],'miss':['Tiếp tục từ ngày hiện tại'],'reward':['Thư trong game']}.get(q['id'],[]):
                        if option not in q['options']:q['options'].append(option)
            if f['key'] in (8,9,16):
                existing={q['id'] for q in f['fields']}
                new=[q for q in fields(f['key']) if q['id'] not in existing]
                if new:
                    f['fields'].extend(new)
                    if f['status']=='CONFIRMED':f['status']='SUGGESTED'
            continue
        f['fields']=fields(f['key'])
        if f['key']==13:
            for t in d['tables']:
                if t['title']!='Gói nạp': continue
                if t['rows'] and all(len(r)==4 and r[2]=='1 lần / 1 ngày' for r in t['rows']):
                    limit=next(q for q in f['fields'] if q['id']=='limit')
                    limit.update(value='Một lần mỗi ngày',original='1 lần / 1 ngày',state='order',source=', '.join(r[0] for r in t['rows']))
                for r in t['rows']:
                    if len(r)!=4:continue
                    q=field('pkg_'+r[0],2,r[1]+' · số lượt',kind='number',source=r[0])
                    q.update(value=r[3],state='order',original=r[3],package=r[0])
                    for issue in d['issues']:
                        if issue['source']==r[0] and (issue.get('referenceTurns') or re.search(r'US_\d+',issue['question'])):
                            old=re.search(r'hay (\d+) lượt',issue['question'])
                            if old:
                                q.update(type='radio',options=[r[3],old[1]],state='conflict',value='',detail=issue['question'])
                                issue.update(owner=f['uid'],field=q['id'])
                                if issue['answer']: q['note']=issue['answer']
                    f['fields'].append(q)
        if f['key'] in (8,9):
            match=re.search(r'\b(\d+) ngày',f['config'].lower())
            if match: f['fields'][1].update(value=match[1],state='order',source=f['source'])
        for issue in d['issues']:
            if issue['source']==f['source'] and issue['question'].startswith(('Điểm danh trên','Cộng lượt khi','Xét từng giao dịch','Mở nhiều lượt')):
                issue.update(owner=f['uid'],field='summary')
    d['formVersion']=2
    return d

def active(f):
    visible={}
    for q in f['fields']:
        dep=q.get('when')
        if dep:
            val=visible.get(dep[0],'')
            if dep[1] not in (val if isinstance(val,list) else [val]): continue
        visible[q['id']]=q['value']
        yield q

def answer(q):
    raw=q['value']
    vals=raw if isinstance(raw,list) else [raw]
    if 'Khác' in vals and not q['other'].strip():return ''
    return ', '.join(q['other'].strip() if x=='Khác' else x for x in vals if x).strip()
