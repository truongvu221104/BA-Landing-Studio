"""Build from a runtime allowlist. Keep raw orders, reports with traces and user state outside."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import os,sys,re,subprocess,json,tempfile
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
out=root/'releases'/'BA-Landing-Studio-v0.4.0-rc1.zip'
out.parent.mkdir(exist_ok=True)
files='app.py run_qa.py config/config.example data/schema.json requirements.txt requirements-qa.txt start.bat run_qa.bat README.md CHANGELOG.md'.split()
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for file in [*map(Path,files),*(p for folder in ['backend','ai','frontend','scripts','tests'] for p in Path(folder).rglob('*'))]:
  if file.name in ('qa_tables.py','report_032.py','tables.mjs'):continue
  if not file.is_file() or file.name!='LICENSE' and file.suffix not in ('.css','.woff2','.svg','.example','.mjs','.py','.js','.ps1','.xlsx','.md','.txt','.html','.bat','.json'):continue
  raw=file.read_bytes()
  assert not re.search(rb'sk-[A-Za-z0-9_-]{20,}',raw)
  z.writestr(file.as_posix(),raw)
 # A distinct demonstration library; never package private orders, templates or personal content.
 from io import BytesIO
 from openpyxl import Workbook
 from backend.engine import analyze,names
 book=Workbook()
 sheet=book.active
 for row in [['Tên Landing','Minh họa • Ngày hội'],['Bắt đầu sự kiện','01/05/2027'],['Kết thúc sự kiện','20/05/2027'],['Nền tảng','Web PC'],['Đăng nhập'],['Điểm danh 7 ngày'],['Đăng ký nhân vật'],['Nạp đúng gói'],['Quay thưởng'],['Lịch sử nhận quà']]:
  sheet.append(row)
 buf=BytesIO();book.save(buf)
 sample=analyze(buf.getvalue(),'Demo.xlsx')
 templates=[]
 for prefix,keys in [('Demo',[1,2,4,8,13,24,27]),('T037 Server',[1,2,4,14,13,16,8])]:
  for k in keys:
   title=names[k-1]
   templates.append(dict(key=k,source=prefix+' · '+title+' (minh họa)',actor='Người chơi',goal=title,benefit='Theo dõi tiến độ sự kiện minh họa',version='demo',preset={},ui=title+' | Text | Ví dụ | Cần rà soát',ac=[['Truy cập','Given đã mở trang When xem khu vực '+title+' Then hiển thị thông tin minh họa']],rules=['Dữ liệu minh họa, cần BA xác minh phạm vi '+title]))
 for f in sample['features']:f['matches']=[x['source'] for x in templates if f['key']==x['key']]
 z.writestr('data/logic.json',json.dumps(templates,ensure_ascii=False))
 z.writestr('data/samples/DEMO.txt','Dữ liệu minh họa, không phải quyết định VH.')
 z.writestr('data/samples/Demo.xlsx',buf.getvalue())
 z.writestr('data/samples/T031.json',json.dumps(sample,ensure_ascii=False))
with ZipFile(out) as z:
 assert z.testzip() is None
 print(len(z.namelist()),out.stat().st_size,flush=True)
 if '--test' in sys.argv:
  with tempfile.TemporaryDirectory(prefix='Bản sạch ') as tmp:
   z.extractall(tmp)
   env=dict(os.environ,PYTHONUTF8='1',PYTHONNOUSERSITE='1')
   for k in ['PYTHONPATH','PYTHONHOME','OPENAI_API_KEY','BA_DATA','BA_REFERENCE','VIRTUAL_ENV','BA_QA_OUTPUT','QA_WIDTH']:env.pop(k,None)
   def run(*cmd):subprocess.run(cmd,cwd=tmp,env=env,check=True)
   run(sys._base_executable,'-I','-m','venv','.venv')
   python=str(Path(tmp)/'.venv'/'Scripts'/'python.exe')
   run(python,'-I','-m','pip','install','--disable-pip-version-check','-q','-r','requirements-qa.txt')
   run(python,'-I','-m','pip','check')
   result=subprocess.run([python,'run_qa.py','startup','business','decisions','stability','images','integrity','recovery','zoom'],cwd=tmp,env=env)
   src=Path(tmp,'artifacts/v0.4.0')
   dest=root/'artifacts/v0.4.0'
   (dest/'test-results/clean.json').write_bytes((src/'test-results/startup-targeted.json').read_bytes())
   for f in (src/'logs').glob('*.log'):(dest/'logs'/('clean-'+f.name)).write_bytes(f.read_bytes())

   result.check_returncode()
