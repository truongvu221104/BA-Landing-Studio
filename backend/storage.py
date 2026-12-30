"""Content addressed releases. manifest.json is the only mutable release pointer."""
import hashlib, io, json, os, re, tempfile, zipfile, stat
from datetime import datetime, timezone
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4
from backend.paths import PROJECT_ROOT

HOME = Path(os.environ.get('BA_HOME') or PROJECT_ROOT / '.studio').absolute()
HEX = r'[a-f0-9]{64}'
ID = r'[a-f0-9]{32}'
LIMIT = 80_000_000

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()

def require(ok, message='Dữ liệu thư viện không hợp lệ'):
    if not ok:
        raise ValueError(message)

def safe(p):
    for part in (p, *p.parents):
        try:info=part.lstat()
        except FileNotFoundError:continue
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024), 'Không hỗ trợ liên kết thư mục')
    return p

def read(p, limit=LIMIT):
    with safe(p).open('rb') as f:
        data=f.read(limit+1)
    require(len(data)<=limit,'Tệp quá lớn')
    return data

def atomic(p, data, immutable=False):
    safe(p).parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as f:
        tmp=Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        if immutable:
            try:
                if os.name=='nt': tmp.rename(p)
                else: os.link(tmp,p)
            except FileExistsError:
                require(read(p)==data,'Trùng mã nhưng khác nội dung')
        else:
            tmp.replace(p)
    finally:
        tmp.unlink(missing_ok=True)

def archive(raw):
    require(len(raw)<=LIMIT)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        require(len(set(names))==len(names)<=5000 and sum(x.file_size for x in z.infolist())<=LIMIT,'ZIP quá lớn hoặc trùng tên')
        for x in z.infolist():
            require(not re.search(r'(^/|\\|:|(^|/)\.\.?(/|$)|vbaproject|activex|embeddings/)',x.filename,re.I)
                    and (x.external_attr>>16)&0o170000!=0o120000 and not x.flag_bits&1,'ZIP có đường dẫn hoặc nội dung bị cấm')
        return {k:z.read(k) for k in names}

def zipdata(files):
    stream=io.BytesIO()
    require(sum(map(len,files.values()))<=LIMIT and len(files)<=5000,'Vượt giới hạn ZIP 80 MB')
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in files.items(): z.writestr(k,v)
    return stream.getvalue()

def validate(m):
    require(m['schema']==1 and m['compatibility']=='0.4.x' and re.fullmatch(ID,m['id']) and type(m['version']) is int and m['version']>0)
    require(all(isinstance(m[k],str) for k in ('created','updated','publisher','change','compatibility')))
    seen=set()
    for x in m['files']:
        h=x['sha256']
        require(re.fullmatch(HEX,h) and x['path']=='objects/'+h+'.json' and h not in seen)
        require(0<x['size']<=LIMIT and 0<x['version']<=m['version'])
        seen.add(h)
    return m

class Folder:
    def __init__(self, root):
        self.root=safe(Path(root))
        self.head=self.root/'manifest.json'

    def manifest(self):
        return validate(json.loads(read(self.head,4_000_000)))

    @contextmanager
    def lock(self):
        p=safe(self.root/'publish.lock')
        try: p.mkdir()
        except FileExistsError: raise ValueError('Đang khóa phát hành. Kiểm tra máy quản lý.')
        try: yield
        finally: p.rmdir()

    def init(self, name):
        self.root.mkdir(parents=True,exist_ok=True)
        with self.lock():
            require(all(p.name=='publish.lock' for p in self.root.iterdir()),'Hãy chọn thư mục trống')
            (self.root/'contributions').mkdir()
            stamp=now()
            self.commit(dict(id=uuid4().hex,schema=1,compatibility='0.4.x',version=1,created=stamp,updated=stamp,
                             publisher=name,files=[],change='Khởi tạo'))

    def blob(self,x):
        data=read(self.root/x['path'],x['size'])
        require(len(data)==x['size'] and digest(data)==x['sha256'],'Sai SHA-256, giữ nguyên bản cục bộ')
        return data

    def snapshot(self,m):
        data=encode(validate(m))
        atomic(self.root/'versions'/(digest(data)+'.json'),data,True)

    def commit(self,m):
        self.snapshot(m)
        atomic(self.head,encode(m))

    def install(self,m,get,restore=False):
        validate(m)
        if self.head.exists():
            old=self.manifest()
            if not restore and old['id']==m['id']:
                require(old['version']<m['version'] or old==m,'Phiên bản cũ hoặc phân nhánh')
            self.snapshot(old)
        count=0
        for x in m['files']:
            p=self.root/x['path']
            if safe(p).exists() and digest(read(p))==x['sha256']: continue
            data=get(x)
            require(digest(data)==x['sha256'] and len(data)==x['size'],'Sai hash tệp')
            atomic(p,data)
            count+=1
        self.records(m)
        self.commit(m)
        return count

    def records(self,m=None):
        from backend.knowledge import validate_record
        manifest=validate(m) if m is not None else self.manifest()
        records=[]
        versions={}
        for x in manifest['files']:
            record=validate_record(json.loads(self.blob(x)))
            require(record['library']==manifest['id'] and record['status']=='Published' and record['base']+1==x['version'])
            for item in record['items']:
                require(item['version']==versions.get(item['id'],0)+1 and item.get('reviewer'),'Sai lịch sử duyệt')
                versions[item['id']]=item['version']
            records.append(record)
        return records

    def export(self):
        m=self.manifest()
        return zipdata({'manifest.json':encode(m),**{x['path']:self.blob(x) for x in m['files']}})

    def restore(self,data):
        files=archive(data)
        m=validate(json.loads(files['manifest.json']))
        require(set(files)=={'manifest.json',*(x['path'] for x in m['files'])})
        return self.install(m,lambda x:files[x['path']],True)

def migrate_assets():
    old=PROJECT_ROOT/'.studio'
    if HOME==old or not old.exists(): return
    for p in safe(old).iterdir():
        if re.fullmatch(HEX+r'\.(png|image)',p.name):
            data=read(p,120_000_000)
            require(digest(data)==p.stem,'Sai hash ảnh cũ')
            backup=HOME/'backups'/'legacy'/p.name
            atomic(backup,data,True)
            require(read(backup,120_000_000)==data)
            atomic(HOME/p.name,data,True)
