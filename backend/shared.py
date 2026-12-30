"""Local registry, offline queue and single-publisher operations."""
import base64, threading, time
import json, os, re, tempfile
from pathlib import Path
from uuid import uuid4
from backend.storage import (HOME, PROJECT_ROOT, ID, HEX, LIMIT, Folder, safe, now,
    read, require, digest, atomic, encode, archive, validate)
from backend.knowledge import (META, KINDS, TYPES, EXTRA, parse_doc, proposal, compare,
    classify, catalogue, validate_record, validate_item, ai_extract)

def filedata(s):
    return base64.b64decode(s,validate=True)

def token(v):
    require(re.fullmatch(ID,v))
    return v

def pack64(b):
    return base64.b64encode(b).decode()

def local_json(p,default=None):
    return json.loads(read(p)) if safe(p).exists() else default

def summary(r):
    return dict({k:v for k,v in r.items() if k!='docx'},hasDoc=bool(r.get('docx')))

def list_json(folder):
    return [json.loads(read(p)) for p in safe(folder).glob('*.json') if re.fullmatch(ID,p.stem)]

class Service:
    def __init__(self,home):
        self.home=home
        self.cache=Folder(home/'library-cache')
        self.queue=home/'pending-contributions'
        self.registry=home/'documents'
        self.config=home/'sharing.json'
        self.guard=threading.RLock()
        self.online=False
        self.remote=None

    def settings(self):
        return local_json(self.config,dict(path='',name='',startup=True))

    def source(self,path):
        p=Path(path)
        require(path and p.is_absolute() and '..' not in p.parts,'Chọn đường dẫn tuyệt đối')
        safe(p)
        for private in (self.home,PROJECT_ROOT):
            require(not p.is_relative_to(private) and not private.is_relative_to(p),'Chọn thư mục riêng bên ngoài ứng dụng và workspace')
        return Folder(p)

    def sync(self,src,change=False):
        self.online=False
        m=src.manifest()
        self.remote=m['version']
        if self.cache.head.exists() and not change:
            require(self.cache.manifest()['id']==m['id'],'Nguồn đã đổi, hãy kết nối lại')
        count=self.cache.install(m,src.blob)
        atomic(self.home/'last-sync.json',encode(dict(at=now(),count=count,version=m['version'])))
        self.online=True

    def state(self):
        m=self.cache.manifest() if self.cache.head.exists() else None
        records=self.cache.records(m) if m else []
        history=[]
        for p in safe(self.cache.root/'versions').glob('*.json'):
            if m and re.fullmatch(HEX,p.stem):
                b=read(p)
                if digest(b)==p.stem:
                    v=validate(json.loads(b))
                    if v['id']==m['id']:history.append(dict(v,key=p.stem))
        from ai.ai_service import usage
        published={r['document'] for r in records}
        return dict(usage=usage(),settings=self.settings(),online=self.online,remote=self.remote,local=m,
                    last=local_json(self.home/'last-sync.json'),history=sorted(history,key=lambda v:-v['version']),
                    records=list(map(summary,records)),items=catalogue(records),queue=list(map(summary,list_json(self.queue))),
                    docs=[dict({k:x[k] for k in ('id','meta','hash','created','extraction')},status='Published' if x['id'] in published else x['status']) for x in list_json(self.registry)],
                    kinds=KINDS,types=TYPES,extra=EXTRA)

    def ingest(self,a):
        meta={k:str(a['meta'].get(k,'')).strip() for k in META}
        require(all(meta[k] for k in ('project','title','version','contributor')),'Thiếu mã, tên dự án, phiên bản hoặc người đóng góp')
        require(not meta['lark'] or meta['lark'].startswith('https://'),'Link phải dùng HTTPS')
        raw=filedata(a['doc'])
        h=digest(raw)
        state=self.state()
        for x in state['docs']+state['records']:
            require(h!=x['hash'] and any(meta[k].casefold()!=x['meta'][k].casefold() for k in ('project','version')),'Trùng tài liệu hoặc phiên bản dự án')
        blocks,warnings=parse_doc(raw)
        uid=uuid4().hex
        folder=self.registry/uid
        diffs=[]
        for k in ('initial','order','reference'):
            if a.get(k):
                b=filedata(a[k])
                if k=='order':
                    require('xl/workbook.xml' in archive(b),'Cần XLSX')
                else:
                    other,notes=parse_doc(b)
                    warnings.extend(notes)
                    if k=='initial':diff = compare(other,blocks); diffs=diff
                atomic(folder/k,b)
        atomic(folder/'final.docx',raw)
        doc=dict(id=uid,meta=meta,hash=h,created=now(),status='Draft',extraction='DOCX',blocks=blocks,
                 warnings=warnings,diffs=diffs,items=[proposal(b,meta) for b in blocks if b['text']])
        atomic(self.registry/(uid+'.json'),encode(doc))
        return self.review(doc)

    def review(self,doc):
        m=self.cache.manifest() if self.cache.head.exists() else None
        items=catalogue(self.cache.records(m)) if m else []
        return dict(doc,base=m and m['version'],library=m and m['id'],matches=[classify(x,items) for x in doc['items']])

    def contribute(self,doc,a):
        m=self.cache.manifest()
        require(m['id']==a['library'] and m['version']==a['base'],'Thư viện đã đổi. Mở lại tài liệu để duyệt.')
        records=self.cache.records(m)
        known=catalogue(records)
        blocks={x['at']:x for x in doc['blocks']}
        meta=doc['meta']
        stamp=now()
        items=[]
        for draft in a['items']:
            if draft.get('decision') not in ('accept','variant','replace'):continue
            x=validate_item({k:draft[k] for k in ('name','description','category','question','kind','type','when','options','at','origin',*EXTRA)})
            block=blocks[x['at']]
            status,old=classify(x,known+items)
            replace=draft['decision']=='replace'
            if status in ('Conflict','Unclear'):require(replace or draft['decision']=='variant','Chọn biến thể hoặc cập nhật rõ ràng')
            if replace:
                require(old and status not in ('Variant','Duplicate'),'Không thể thay thế biến thể khác')
                require(old['id']==draft.get('comparedId'),'Mục đối chiếu đã đổi. Lưu nháp và kiểm tra lại.')
            if draft['decision']=='variant' and status!='Duplicate':status='Variant'
            merge=replace or status=='Duplicate'
            source=dict(project=meta['project'],document=doc['id'],version=meta['version'],hash=doc['hash'],
                        at=x['at'],ids=block['ids'],text=block['text'])
            if status=='Duplicate': x=old.copy()
            elif x['description']!=block['text'] and x['origin']=='DOCX':x['origin']='BA'
            x.update(id=old['id'] if merge else uuid4().hex,version=old['version']+1 if merge else 1,
                     classification=status,source=source,sources=(old['sources'] if merge else [])+[source],
                     review='Approved',created=old['created'] if merge else stamp,updated=stamp,contributor=meta['contributor'])
            x['at']=source['at']
            items.append(x)
        require(items,'Chưa chấp nhận mục nào')
        for existing in list_json(self.queue):
            if existing['hash']==doc['hash'] and existing['base']==m['version'] and existing['library']==m['id']:
                keys=('at','description','category','question','name','options','type','when','kind',*EXTRA)
                def content(batch):return [[item[k] for k in keys] for item in batch]
                require(content(existing['items'])!=content(items),'Đã tạo đóng góp giống hệt cho bản này')
        r=validate_record(dict(id=uuid4().hex,library=m['id'],base=m['version'],created=stamp,meta=meta,hash=doc['hash'],
                      document=doc['id'],items=items,status='Pending Review',conflict=''))
        if a.get('includeDoc') is True:
            raw=read(self.registry/doc['id']/'final.docx',30000000)
            require(digest(raw)==doc['hash'],'Sai hash tài liệu')
            parse_doc(raw)
            r['docx']=pack64(raw)
        require(len(encode(r))<=LIMIT)
        atomic(self.queue/(r['id']+'.json'),encode(r),True)
        doc['status']='Pending Review'

    def inbox(self,src):
        m=src.manifest()
        existing=src.records(m)
        result=[]
        for p in safe(src.root/'contributions').glob('*.json'):
            if not re.fullmatch(ID,p.stem): continue
            data=read(p)
            r=validate_record(json.loads(data))
            require(r['id']==p.stem and r['library']==m['id'])
            status='Pending Review'
            if any(x['id']==p.stem for x in existing):status='Published'
            elif any(x['hash']==r['hash'] or all(x['meta'][k].casefold()==r['meta'][k].casefold() for k in ('project','version')) for x in existing):status='Duplicate'
            elif m['version']!=r['base']:status='Conflict'
            else:
                decision=local_json(src.root/'reviews'/p.name)
                if decision and decision['hash']==digest(data):status=decision['status']
            result.append(dict(record=r,status=status,hash=digest(data)))
        return result

    def publish(self,src,a,name):
        with src.lock():
            m=src.manifest()
            src.records(m)
            require(a['version']==m['version'] and self.cache.manifest()==m,'Hãy đồng bộ và duyệt lại')
            files=m['files'].copy()
            if a['op']=='rollback':
                h=a['key']
                require(re.fullmatch(HEX,h))
                raw=read(self.cache.root/'versions'/(h+'.json'))
                old=validate(json.loads(raw))
                require(digest(raw)==h and old['id']==m['id'] and old['version']<m['version'])
                src.records(old)
                files=old['files']
                change='Khôi phục v'+str(old['version'])
            else:
                row=next((x for x in self.inbox(src) if x['hash']==a['hash']),None)
                require(row and row['status'] in ('Pending Review','Approved'),'Đóng góp đã đổi, trùng hoặc xung đột')
                r=row['record']
                if a['op']!='publish':
                    atomic(src.root/'reviews'/(r['id']+'.json'),encode(dict(hash=row['hash'],reviewer=name,at=now(),
                        status='Approved' if a['op']=='approve' else 'Rejected')))
                    return
                require(row['status']=='Approved','Chưa duyệt')
                if r.get('docx'):
                    raw=filedata(r['docx'])
                    require(digest(raw)==r['hash'],'Sai hash tài liệu')
                    evidence={b['at']:b['text'] for b in parse_doc(raw)[0]}
                    require(all(evidence.get(x['at'])==x['source']['text'] for x in r['items']),'Trích dẫn không khớp tài liệu')
                known=catalogue(src.records(m))
                for x in r['items']:
                    status,old=classify(x,known)
                    previous=next((v for v in known if v['id']==x['id']),None)
                    require(x['version']==(previous['version']+1 if previous else 1)
                            and (status!='Duplicate' or previous==old),'Trùng hoặc sai phiên bản nghiệp vụ')
                    x['reviewer']=name
                    known.append(x)
                data=encode(dict(r,status='Published',publisher=name))
                h=digest(data)
                path='objects/'+h+'.json'
                atomic(src.root/path,data,True)
                files.append(dict(path=path,size=len(data),sha256=h,version=m['version']+1))
                change=r['meta']['project']+' · '+r['id']
            require(src.manifest()==m,'Thư viện đã thay đổi')
            src.snapshot(m)
            new=dict(m,files=files,version=m['version']+1,change=change,publisher=name,updated=now())
            src.records(new)
            src.commit(new)
        self.sync(src)

    def run(self,a):
        op=a['op']
        cfg=self.settings()
        if op=='state':return self.state()
        if op=='disconnect':
            atomic(self.config,encode(dict(cfg,path='')))
            self.online=False
            self.remote=None
            return self.state()
        if op=='download':
            record=next(x for x in self.cache.records() if x['id']==token(a['id']))
            raw=filedata(record['docx'])
            require(digest(raw)==record['hash'])
            parse_doc(raw)
            return record['docx']
        if op=='export':return pack64(self.cache.export())
        if op=='restore':
            self.cache.restore(filedata(a['zip']))
            return self.run(dict(op='disconnect'))
        if op=='metadata':
            from ai.review_tasks import run
            blocks,_=parse_doc(filedata(a['doc']))
            return run('metadata',{b['at']:b['text'][:500] for b in blocks[:10]},self.home/'documents'/'ai')
        if op=='import':return self.ingest(a)
        if op in ('open','ai','draft','contribute','advice'):
            p=self.registry/(token(a['id'])+'.json')
            doc=json.loads(read(p))
            if op=='advice':
                from ai.review_tasks import run
                task=a['task']
                rows={b['at']:{'final':b['text']} for b in doc['blocks'] if b['at'] in a['selected']}
                if task in ('matching','conflict'):
                    for x,(_,peer) in zip(doc['items'],self.review(doc)['matches']):
                        if peer and x['at'] in rows:rows[x['at']]['similar']=peer['description']
                if task in ('comparison','improvement'):
                    before={v['after']:v['before'] for v in doc['diffs']}
                    for row in rows.values():row['initial']=before.get(row['final'],'')
                result=run(task,rows,self.registry/doc['id'])
                doc.setdefault('advice',{})[task]=result
            if op=='ai':
                blocks=[b for b in doc['blocks'] if b['at'] in a['selected']]
                key=digest(encode([blocks,os.getenv('BA_MODEL'),1]))
                cache=self.registry/doc['id']/(key+'.json')
                response=local_json(cache)
                if response is None:
                    response=ai_extract(blocks)
                    atomic(cache,encode(response))
                proposals,doc['usage']=response
                replaces={x['at'] for x in proposals}
                doc['items']=[x for x in doc['items'] if x['at'] not in replaces or x.get('decision')]+proposals
                doc['extraction']='AI'
            if op in ('draft','contribute'):
                valid_at={b['at'] for b in doc['blocks']}
                require(isinstance(a['items'],list) and all(x['at'] in valid_at and isinstance(x['category'],str) and isinstance(x['description'],str) and x['kind'] in KINDS for x in a['items']))
                doc['items']=a['items']
                if op=='contribute':self.contribute(doc,a)
            if op!='open':atomic(p,encode(doc))
            return self.review(doc)
        if op in ('connect','init','test','seed'):
            cfg=dict(path=a['path'].strip(),name=a['name'].strip(),startup=bool(a['startup']))
        src=self.source(cfg['path'])
        name=cfg['name']
        if op=='test':
            list(src.root.iterdir())
            contribution='chưa có thư mục nhận'
            if safe(src.root/'contributions').is_dir():
                try:
                    with tempfile.NamedTemporaryFile(dir=src.root/'contributions'):pass
                    contribution='gửi được đóng góp'
                except OSError:contribution='không ghi được đóng góp'
            try:
                with tempfile.NamedTemporaryFile(dir=src.root):pass
                return 'Đọc và ghi được thư mục gốc · '+contribution
            except OSError:return 'Chỉ đọc được thư mục gốc · '+contribution
        require(name,'Nhập tên BA')
        if op=='seed':
            data=filedata(a['zip'])
            safe(self.home).mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=self.home) as tmp:
                staged=Folder(Path(tmp))
                staged.restore(data)
                require(not src.root.exists(),'Chọn đường dẫn thư mục mới chưa tồn tại')
                src.root.mkdir(parents=True)
                with src.lock():
                    (src.root/'contributions').mkdir()
                    src.install(staged.manifest(),staged.blob)
            return 'Đã phục hồi thư viện vào thư mục mới. Kiểm tra trước khi kết nối.'
        if op=='init':src.init(name)
        if op in ('sync','connect','init'):
            self.sync(src,op!='sync')
            if op!='sync':atomic(self.config,encode(cfg))
        elif op=='send':
            p=token(a['id'])+'.json'
            data=read(self.queue/p)
            r=validate_record(json.loads(data))
            m=src.manifest()
            require(r['base']==m['version'] and r['library']==m['id'],'Xung đột phiên bản. Đồng bộ và mở lại tài liệu.')
            atomic(src.root/'contributions'/p,data,True)
        elif op=='previewDoc':
            row=next(r for r in self.inbox(src) if r['hash']==a['hash'])
            raw=filedata(row['record']['docx'])
            require(digest(raw)==row['record']['hash'])
            parse_doc(raw)
            return row['record']['docx']
        elif op=='inbox':return [dict(row,record=summary(row['record'])) for row in self.inbox(src)]
        elif op=='backup':return pack64(src.export())
        elif op in ('approve','reject','publish','rollback'):self.publish(src,a,name)
        else:raise ValueError('Thao tác không hợp lệ')
        return self.state()

    def request(self,a):
        if a['op']=='state':return self.state()
        with self.guard:
            for attempt in range(2):
                try:
                    result=self.run(a)
                    if a['op']=='sync':self.log('OK')
                    return result
                except OSError:
                    self.online=False
                    if attempt or a['op']!='sync':
                        self.log('IO')
                        raise ValueError('Không truy cập được thư mục. Kiểm tra mạng, đường dẫn và quyền.') from None
                    time.sleep(.3)
                except ValueError:
                    if a['op']=='sync':self.log('INVALID')
                    raise

    def log(self,status):
        safe(self.home).mkdir(parents=True,exist_ok=True)
        with safe(self.home/'sync.log').open('a') as f:f.write(now()+' '+status+'\n')

service=Service(HOME)
