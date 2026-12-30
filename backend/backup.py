"""Offline local backup. Restore only into a new sibling directory."""
import argparse, json, os, re, shutil, tempfile, zipfile
from pathlib import Path
from backend.storage import HOME, safe, require, encode, digest, read, atomic, Folder

MAX=4_000_000_000
ALLOWED={'workspace','orders','exports','drafts','backups','library-cache','documents','pending-contributions'}

def valid(name):
    parts=name.split('/')
    require(all(re.fullmatch(r'[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*',p) and not Path(p).is_reserved() for p in parts))
    require((len(parts)>1 and parts[0] in ALLOWED) or name in ('sharing.json','last-sync.json','sync.log')
            or re.fullmatch(r'[0-9a-f]{64}\.(png|image|json)',name))
    require(parts[-1].endswith(('.png','.image','.json','.log','.docx','.xlsx')) or parts[-1] in ('order','initial','reference'))

def check(file,dest=None):
    with zipfile.ZipFile(safe(file)) as z:
        names=z.namelist()
        require(len(set(x.casefold() for x in names))==len(names)<100000 and sum(x.file_size for x in z.infolist())<=MAX)
        require(z.getinfo('inventory.json').file_size<16000000)
        inv=json.loads(z.read('inventory.json'))
        require(inv['schema']==1 and set(names)=={'inventory.json',*inv['files']})
        for name,h in inv['files'].items():
            valid(name)
            require(z.getinfo(name).file_size<=150000000)
            data=z.read(name)
            require(digest(data)==h,'Sai SHA-256 trong backup')
            if name.endswith('.json'):json.loads(data)
            if dest:atomic(dest/name,data,True)
        return len(names)-1

def backup(home,file):
    require(safe(home).is_dir() and not safe(file).exists() and not file.is_relative_to(home))
    files={}
    file.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=file.parent) as tmp:
        p=Path(tmp)/'copy.zip'
        with zipfile.ZipFile(p,'x',zipfile.ZIP_DEFLATED) as z:
            for base,dirs,names in os.walk(home,onerror=lambda e:(_ for _ in ()).throw(e)):
                for folder in dirs:safe(Path(base)/folder)
                for name in names:
                    path=safe(Path(base)/name)
                    key=path.relative_to(home).as_posix()
                    valid(key)
                    data=read(path,150000000)
                    files[key]=digest(data)
                    z.writestr(key,data)
            z.writestr('inventory.json',encode(dict(schema=1,files=files)))
        count=check(p)
        if os.name=='nt':p.rename(file)
        else:os.link(p,file)
    return count

def restore(file,dest):
    require(not safe(dest).exists(),'Chọn thư mục mới')
    dest.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(dir=dest.parent))
    try:
        count=check(file,stage)
        cache=Folder(stage/'library-cache')
        if cache.head.exists():cache.records()
        cfg=stage/'sharing.json'
        if cfg.exists():
            atomic(cfg,encode(dict(json.loads(read(cfg)),path='',startup=False)))
        stage.rename(dest)
        return count
    finally:
        if stage.exists():shutil.rmtree(stage)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['backup','check','restore'])
    parser.add_argument('file',type=Path)
    parser.add_argument('--dest',type=Path)
    args=parser.parse_args()
    file=args.file.absolute()
    if args.action=='restore' and not args.dest:parser.error('Cần --dest')
    print({'backup':lambda:backup(HOME,file),'restore':lambda:restore(file,args.dest.absolute()),'check':lambda:check(file)}[args.action](),'tệp')
