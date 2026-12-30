"""Optional checklists. No default answers or retroactive project migration."""
from backend.configuration import field,active,answer
from backend.studio import signature
from backend.validation import problems
import re

CHECKS={
    8:['Cần bấm điểm danh hay tự ghi nhận?', 'Giờ đặt lại ngày', 'Múi giờ áp dụng', 'Điều kiện tài khoản và nhân vật', 'Giới hạn nhận bù', 'Khi sự kiện kết thúc'],
    13:['Mã gói và mệnh giá hợp lệ','Có cộng dồn các gói nhỏ không?', 'Thời gian ghi nhận', 'Giao dịch thất bại hoặc trùng'],
    14:['Nguồn và phạm vi giao dịch hợp lệ','Thời gian ghi nhận','Đơn vị và mốc nạp','Xử lý giao dịch hoàn tiền','Xử lý giao dịch về chậm'],
    24:['Điều kiện cấp lượt','Cách tích lũy và giới hạn lượt','Tỷ lệ và số lượng phần thưởng','Thời điểm trừ lượt','Quay thất bại hoặc gửi trùng','Lịch sử nhận thưởng']
}

def checklist(key):
    out=[]
    for i,label in enumerate(CHECKS.get(key,[])):
        out.append(field('check_'+str(key)+'_'+str(i),1,label,kind='time' if label=='Giờ đặt lại ngày' else 'textarea'))
    if key==0 or 8<=key<=26:
        for name,label,dep in [
            ('manual','Điều kiện bật, tắt và trạng thái nút nhận',['claim','Người chơi bấm nhận']),
            ('codes','Cách cấp và số lượng mã',['reward','Giftcode']),
            ('emptyCodes','Khi hết mã',['reward','Giftcode']),
            ('unique','Giới hạn và cách chống nhận trùng',None),
            ('out','Khi hết phần thưởng',None)]:
            out.append(field('check_'+name,3,label,kind='textarea',when=dep))
    for q in out:
        q.update(required=True,severity='review',version=1,source='Checklist BA',detail='Cần làm rõ để viết điều kiện nghiệm thu và kiểm thử ngoại lệ.')
    return out

def linked(project,f):
    for s in project.get('screens',[]):
        if not s.get('skip') and f.get('uid') in s['links'] and s.get('stamp')==signature(s,project):
            yield s

def match_screens(project,f):
    rows=[]
    for screen in linked(project,f):
        rows.extend(' '.join(r['cells'])[:300] for r in screen['rows'])
    return rows[:12]

def conflicts(f,rows):
    values={q['id']:answer(q) for q in active(f) if q['state']!='na'}
    result=problems(f)
    for row in [f.get('orderExcerpt',''),*rows]:
        text=row.casefold()
        if (values.get('claim')=='Tự động cộng' and re.search(r'(bấm|nút|nhấn) nhận',text)
            or values.get('claim')=='Người chơi bấm nhận' and 'tự động cộng' in text
            or values.get('progress')=='Liên tiếp' and 'không cần liên tiếp' in text
            or values.get('progress')=='Tích lũy' and 'bắt buộc liên tiếp' in text):
            result.append('Đối chiếu cấu hình với nguồn • '+row[:300])
    return result
