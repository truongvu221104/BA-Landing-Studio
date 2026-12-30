from app import *
from jsonschema import validate
def obj(**props):
 return dict(type='object',properties=props,required=list(props))
def arr(x):return dict(type='array',items=x)
s=dict(type='string')
schema=obj(schema=dict(const='1.0'),file=s,meta=dict(type='object',additionalProperties=obj(value=s,source=s)),issues=arr(obj(question=s,source=s,answer=s)),features=arr(obj(name=s,key=dict(type='integer'),mode=dict(enum=['Reuse','Modify','Configure','New']),status=dict(enum=['EXTRACTED','INHERITED','SUGGESTED','CONFIRMED','NOT_APPLICABLE']),actor=s,goal=s,benefit=s,ac=s,rules=s,ui=s,config=s,source=s,matches=arr(s))),tables=arr(obj(title=s,rows=arr(arr(s)))),sheets=arr(obj(name=s,rows=dict(type='object'),merged=arr(s),images=arr(s))))
feature_schema=schema['properties']['features']['items']['properties']
question=obj(id=s,group=s,label=s,source=s,type=dict(enum=['radio','multi','number','text']),options=arr(s),state=s,value=dict(anyOf=[s,arr(s)]),other=s,note=s)
feature_schema.update(uid=s,fields=arr(question),vh=s,approved=dict(type='array'),generated=obj(ac=s,rules=s,ui=s,flow=s,goal=s,benefit=s))
schema['properties']['screens']={'type': 'array', 'items': {'type': 'object', 'required': ['name', 'kind', 'links', 'pics', 'rows', 'questions', 'wide', 'note', 'diff'], 'properties': {'name': {'type': 'string'}, 'kind': {'type': 'string'}, 'links': {'type': 'array'}, 'pics': {'type': 'array'}, 'rows': {'type': 'array'}, 'questions': {'type': 'array'}, 'wide': {'type': 'boolean'}, 'note': {'type': 'string'}, 'diff': {'type': 'string'}}}}
Path('data/schema.json').write_text(json.dumps(schema,indent=2))
for p in Path('data/samples').glob('*.json'):validate(json.loads(p.read_text('utf8')),schema)
d=json.loads(Path('data/samples/T031.json').read_text('utf8'))
d['features']=[next(f for f in d['features'] if f['key']==x['key']) for x in library[:8]]
for f,x in zip(d['features'],library):
 f.update(reference=x['source'],actor=x['actor'],goal=x['goal'],benefit=x['benefit'],ac='\n'.join(' | '.join(a).replace('\n',' ') for a in x['ac']),rules='\n'.join(x['rules']),status='INHERITED',config='Đối chiếu Order và tài liệu gốc trước khi duyệt.')
validate(d,schema)
Path('data/samples/Review.json').write_text(json.dumps(d,ensure_ascii=False),'utf8')
b=word(d)
assert len(Document(io.BytesIO(b)).tables[2].rows)==9
Path('data/samples/T031-Review.docx').write_bytes(b)
print('PASS JSON Schema, T031 reference scope 8 US')
d['issues']=[];d['tables']=[];d['features']=d['features'][:1]
d['features'][0].update(ac='Test | Given A When B Then C',rules='Test',status='CONFIRMED')
for x in d['meta'].values():x['value']='Test'
f=d['features'][0]
for q in active(f):
 q.update(value='Không áp dụng',state='na')
f['fields'][0].update(value='Trong game',state='ba')
f['generated']=generate(f)
f['approved']=f['generated'].pop('approved')
assert Document(io.BytesIO(word(d,True))).tables
print('PASS synthetic final export')
