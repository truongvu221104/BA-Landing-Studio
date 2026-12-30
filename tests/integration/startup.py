import os,socket,subprocess,sys,time,urllib.request,psutil
from pathlib import Path
def launch(cmd,port,**opts):
 env=dict(os.environ,BA_PORT=str(port),**opts)
 t=time.perf_counter()
 with Path('boot.log').open('wb') as log:
  proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env)
  try:
   for _ in range(1800):
    addresses=[s for s in Path('boot.log').read_text(errors='replace').splitlines() if s.startswith('http://127.0.0.1:')]
    if addresses:break
    if proc.poll()!=None:raise RuntimeError(Path('boot.log').read_text(errors='replace')[-500:])
    time.sleep(.1)
   addr=addresses[-1]
   assert b'BA Studio' in urllib.request.urlopen(addr,timeout=5).read()
   print(cmd[0],addr,round(time.perf_counter()-t,3),flush=True)
   return addr
  finally:
   if proc.poll() is None:
    children=psutil.Process(proc.pid).children(recursive=True)
    for p in reversed(children):
     try:p.terminate()
     except psutil.NoSuchProcess:pass
    proc.terminate();proc.wait(timeout=10)
with socket.socket() as s:
 s.bind(('127.0.0.1',0));s.listen()
 port=s.getsockname()[1]
 assert not launch([sys.executable,'app.py','test'],port).endswith(':'+str(port))
if os.name=='nt':
 import venv
 venv.EnvBuilder(with_pip=False).create('.venv')
 envpath=str(Path(sys.executable).parent.parent/'Lib/site-packages')+os.pathsep+os.environ['PYTHONPATH']
 for _ in range(2):launch(['cmd.exe','/c','start.bat','test'],0,PIP_NO_INDEX='1',PYTHONPATH=envpath)
