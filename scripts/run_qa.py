"""Run from a disposable source copy. Never write to the bundled samples."""
import os,sys,shutil,tempfile,subprocess,socket,json,time
from pathlib import Path
base=Path(__file__).resolve().parents[1]
art=Path(os.getenv('BA_QA_OUTPUT',base/'artifacts'/'v0.4.0')).resolve()
for folder in ['logs','screenshots','traces','documents','test-results']:
 (art/folder).mkdir(parents=True,exist_ok=True)
env=dict(os.environ,PYTHONUTF8='1',QA_ART=str(art),PYTHONPATH='.')
for k in ('OPENAI_API_KEY','BA_BROWSER','BA_HOME'):env.pop(k,None)
edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
if edge.exists():env.setdefault('BA_CHROME',str(edge))
data=Path(os.getenv('BA_DATA',base/'test-data')).resolve()
env['BA_DATA']=str(data)
results={}
with tempfile.TemporaryDirectory(prefix='BA thử ') as tmp:
 root=Path(tmp)
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0))
  port=str(sock.getsockname()[1])
 env['QA_PORT']=port
 (art/'performance').mkdir(exist_ok=True)
 for f in ['app.py','run_qa.py','start.bat','run_qa.bat','requirements.txt','requirements-qa.txt']:
  shutil.copyfile(base/f,root/f)
 for folder in ['backend','ai','frontend','scripts','tests']:
  shutil.copytree(base/folder,root/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
 for n in ['test.py','check_flow.py','workflow.js','studio_flow.js','test_studio.py']:
  f=root/'tests'/'legacy'/n
  f.write_bytes(f.read_bytes().replace(b'8765',port.encode()))
 reference=Path(os.environ.get('BA_REFERENCE',base)).resolve()
 # Support reference archives from both the old flat and new grouped layout.
 reference_data=reference/'data' if (reference/'data'/'logic.json').is_file() else reference
 (root/'data').mkdir()
 shutil.copyfile(base/'data'/'schema.json',root/'data'/'schema.json')
 shutil.copyfile(reference_data/'logic.json',root/'data'/'logic.json')
 shutil.copytree(reference_data/'samples',root/'data'/'samples')
 demo=(reference_data/'samples'/'DEMO.txt').exists()
 private={'smoke','schema','orders','import_browser','flow','studio','browser','catalog','output','mock_ai','ai_pipeline','reuse','scope','journeys','instant_orders'}
 selected=set(sys.argv[1:])
 def blocked(name):
  if not selected or name in selected:
   results[name]=['BLOCKED',0];print(name,'BLOCKED • thiếu dữ liệu tham chiếu hoặc Order',flush=True)
 def run(name,*cmd,**opts):
  if len(sys.argv)>1 and name not in sys.argv[1:]:return
  if demo and name in private:return blocked(name)
  t=time.perf_counter()
  with (art/'logs'/(name+'.log')).open('wb') as log:
   try:
    code=subprocess.run(cmd,cwd=root,env={**env,**opts},stdout=log,stderr=subprocess.STDOUT,timeout=3900 if name=='soak' else 900).returncode
   except (OSError,subprocess.TimeoutExpired) as e:
    log.write(str(e).encode());code=1
  results[name]=['FAIL' if code else 'PASS',round(time.perf_counter()-t,3)]
  print(name,results[name],flush=True)
 py=sys.executable
 if 'clipboard' in sys.argv:run('clipboard',py,'tests/clipboard_windows.py')
 if 'soak' in sys.argv:run('soak',py,'tests/stability.py','--soak')
 if data.exists() and not demo:
  for code,prefix in [('T031','01-Phi'),('T028','05-T028'),('T037','03-T037-3-3')]:
   shutil.copyfile(next(data.glob('*'+code+'*.xlsx')),root/(prefix+'-'+code+'.xlsx'))
  run('orders',py,'tests/legacy/test.py','.')
  if results.get('orders',[''])[0]=='PASS':
   for f in (root/'data'/'samples').glob('T0??.docx'):shutil.copyfile(f,art/'documents'/f.name)
 else:blocked('orders')
 if data.exists() and not demo:run('import_browser',py,'tests/legacy/test.py','.','--browser')
 else:blocked('import_browser')
 run('schema',py,'tests/legacy/verify.py')
 run('smoke','node','tests/legacy/smoke.js')
 run('flow',py,'tests/legacy/check_flow.py')
 run('studio',py,'tests/legacy/test_studio.py')
 run('browser',py,'tests/legacy/test_studio.py',BA_BROWSER='1')
 run('stability',py,'tests/stability.py')
 for folder in ['unit','regression','integration','e2e']:
  for f in sorted((root/'tests'/folder).glob('*.py')):
   if f.stem=='instant_orders' and any(not list(data.glob('*'+code+'*.xlsx')) for code in ['T031','T037','T028']):blocked(f.stem)
   elif f.stem in ('scope','journeys') and not data.exists():blocked(f.stem)
   else:run(f.stem,py,str(f))
(art/'test-results'/('suite.json' if len(sys.argv)==1 else sys.argv[1]+'-targeted.json')).write_text(json.dumps(results,indent=2))
sys.exit(any(v[0]!='PASS' for v in results.values()))
