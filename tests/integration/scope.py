from app import *
from openpyxl import Workbook
import re
orders=Path(os.environ['BA_DATA'])
if not orders.exists():raise FileNotFoundError('Cần BA_DATA')
raw=next(orders.glob('*T031*.xlsx')).read_bytes()
d=analyze(raw,'Mùa đông đổi tên.xlsx')
w=Workbook();w.active.append(['Tên Landing','Không thuộc dự án nguồn'])
w.active.append(['1','Nạp 4.250 OnG','1','50'])
b=io.BytesIO();w.save(b)
other=analyze(b.getvalue(),'T031-copy.xlsx')
assert not any('US_007' in q['question'] for q in other['issues'])
assert not any(f['key'] in (8,9) for f in other['features'])
assert len([q for q in d['issues'] if 'US_007' in q['question']])==2
assert {8,9}<={f['key'] for f in d['features']}
print('PASS matching references by scope, independent of file name')
