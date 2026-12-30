let questionFilter='all'
let selected=0, proposal=null
const groups=['Chức năng','Điều kiện','Phần thưởng','Ngoại lệ','Thông tin chưa rõ']
const titles={template:'Gợi ý từ mẫu',order:'Từ Order',conflict:'Mâu thuẫn',waiting:'Chờ VH',ba:'BA đã chọn',vh:'VH đã chốt',na:'Không áp dụng'}
const arr=v=>Array.isArray(v)?v:[v]
function visible(f){
 const answers=new Map()
 return (f.fields||[]).filter(q=>{
  if(q.when&&!arr(answers.get(q.when[0])).includes(q.when[1]))return false
  answers.set(q.id,q.value);return true
 })
}
function value(q){
 const vals=arr(q.value)
 if(vals.includes('Khác')&&!q.other.trim())return ''
 return vals.map(v=>v==='Khác'?q.other:v).join(', ').trim()
}
function pending(q){return (q.state!=='na'&&q.type.endsWith('Range')&&(!q.value.includes(' / ')||q.value.split(' / ').some(x=>!x)))||!value(q)||['waiting','conflict'].includes(q.state)}
function focusFeature(i){selected=i;tab=1;proposal=null;render();document.getElementById('formTop')?.scrollIntoView({block:'start'})}
function invalidate(f){
 f.status='SUGGESTED';proposal=null
 for(const x of d.issues)if(x.owner===f.uid)x.answer=''
 save()
}
function choose(j,v,mode='pick'){
 const f=d.features[selected],q=f.fields[j]
 if(q.state==='vh' && mode!=='note'){
  if(!confirm('Thay quyết định VH đã chốt? Bản trước sẽ được lưu trong lịch sử.')){render();return}
  ;(d.decisions??=[]).push({uid:f.uid,field:q.id,before:structuredClone(q),at:new Date().toISOString()})
  q.state='ba'
 }
 if(mode==='note')q.note=v
 else if(mode==='other'){q.other=v;q.state='ba'}
 else if(mode==='state'){
  q.state=v;q.value=v==='na'?'Không áp dụng':''
 }else{
  if(q.type==='multi'){
   let a=Array.isArray(q.value)?q.value:[]
   q.value=a.includes(v)?a.filter(x=>x!==v):[...a,v]
  }else q.value=v
  q.state='ba'
 }
 invalidate(f)
 if(['input','other','note'].includes(mode)){
  document.getElementById('preview').innerHTML=''
  document.getElementById('progress').textContent=progress(f)
  document.getElementById('state'+j).textContent=titles[q.state]||q.source
 }else render()
}
function confirmedByVH(j){
 const f=d.features[selected],q=f.fields[j]
 if(!value(q)||q.state==='na')return alert('Hãy chọn hoặc nhập nội dung VH đã chốt.')
 q.state='vh';invalidate(f);render()
}
function progress(f){
 const qs=visible(f).filter(q=>q.state!=='na')
 const done=qs.filter(q=>!pending(q)).length
 return done+' / '+qs.length+' đã điền · '+(qs.length?Math.round(100*done/qs.length)+'%':'—')+' · Chưa rõ '+(qs.length-done)+' · Mâu thuẫn '+qs.filter(q=>q.state==='conflict').length+' · Đã chốt '+qs.filter(q=>['vh','ba'].includes(q.state)).length
}
function question(f,q){
 const j=f.fields.indexOf(q)
 const inputs=['number','text','time','date'].includes(q.type)
 const checked=arr(q.value)
 let html=inputs?'<input type="'+q.type+'" '+(q.type==='number'?'min="1" step="1"':'')+' aria-label="'+esc(q.label)+'" value="'+esc(q.state==='na'?'':q.value)+'" oninput="choose('+j+',this.value,\'input\')">':
 '<div class="pills">'+[...new Set([...q.options,'Khác'])].map(v=>'<label><input type="'+(q.type==='multi'?'checkbox':'radio')+'" name="q'+j+'" value="'+esc(v)+'" '+(checked.includes(v)?'checked':'')+' onchange="choose('+j+',this.value)">'+esc(v)+'</label>').join('')+'</div>'
 if(['text','textarea'].includes(q.type))html='<textarea oninput="choose('+j+',this.value,\'input\')">'+esc(q.state==='na'?'':q.value)+'</textarea>'
 if(['dateRange','timeRange'].includes(q.type)){
  const vals=(q.state==='na'?'':q.value).split(' / ')
  html=[0,1].map(i=>'<input type="'+(q.type==='dateRange'?'date':'time')+'" value="'+esc(vals[i])+'" onchange="choose('+j+',Array.from(this.parentNode.querySelectorAll(&quot;input&quot;)).map(e=>e.value).join(&quot; / &quot;))">').join('')
  html='<div class=grid>'+html+'</div>'
 }
 if(['repeat','table'].includes(q.type)){
  const cols=q.type==='table'?Math.max(2,q.options.length):1
  const rows=(q.state==='na'?'':q.value).split('\n')
  html='<div class=series>'+rows.map((row,i)=>'<div class=grid>'+Array.from({length:cols},(_,c)=>'<input placeholder="'+esc(q.options[c]||'Nội dung')+'" value="'+esc(row.split('|')[c])+'" oninput="seriesEdit('+j+',this)">').join('')+'<button onclick="seriesEdit('+j+',this,true)">Xóa dòng</button></div>').join('')+'<button onclick="choose('+j+',d.features[selected].fields['+j+'].value+String.fromCharCode(10))">Thêm dòng</button></div>'
 }
 if(q.type==='radio'&&q.options.length>=3)html+='<label>Chọn nhanh<select onchange="choose('+j+',this.value)"><option disabled '+(!q.value||q.state==='na'?'selected':'')+'>Chưa chọn</option>'+[...new Set([...q.options,'Khác'])].map(o=>'<option '+(q.value===o?'selected':'')+'>'+esc(o)+'</option>').join('')+'</select></label>'
 if(checked.includes('Khác'))html+='<textarea required placeholder="Nhập quy định riêng đã thống nhất với VH" oninput="choose('+j+',this.value,\'other\')">'+esc(q.other)+'</textarea>'
 return '<section class="question"><div class=row><b>'+esc(q.label)+'</b><span id=state'+j+' class="tag '+(pending(q)?'warn':'')+'">'+esc(titles[q.state]||q.source)+'</span></div>'+
 '<small>'+esc(q.source)+' · '+(pending(q)?'Chưa xác nhận':esc(titles[q.state]))+'</small>'+(q.detail?'<p class=conflict>'+esc(q.detail)+'</p>':'')+(q.original?'<small>Order · '+esc(q.original)+' · '+esc(q.source)+'</small>':'')+html+
 '<div class="tools"><button onclick="choose('+j+',\'waiting\',\'state\')">Chờ VH</button>'+
 (!q.package?'<button onclick="choose('+j+',\'na\',\'state\')">Không áp dụng</button>':'')+
 '<button onclick="confirmedByVH('+j+')">VH đã chốt</button><button onclick="choose('+j+',\'\',\'state\')">Đặt lại</button></div>'+
 '<input class=note placeholder="Nguồn xác nhận hoặc ghi chú VH" value="'+esc(q.note)+'" oninput="choose('+j+',this.value,\'note\')"></section>'
}
function seriesEdit(j,node,remove=false){
 const box=node.closest('.series')
 if(remove)node.parentNode.remove()
 choose(j,Array.from(box.querySelectorAll('.grid'),r=>Array.from(r.querySelectorAll('input'),e=>e.value.replaceAll('|','/')).join('|')).join('\n'),remove?'pick':'input')
}
async function referenceCheck(){
 const f=d.features[selected],before=JSON.stringify(f)
 try{
  const data=await(await post('references',JSON.stringify(d),{Feature:String(selected)})).json()
  if(tab!==1||f!==d.features[selected]||before!==JSON.stringify(f))return
  const additions=data.fields.filter(x=>!f.fields.some(q=>q.id===x.id))
  const report=[...data.warnings,...data.screens.map(row=>'Giao diện · '+row)].join('\n')
  if(!additions.length)return alert(report||'Không phát hiện vấn đề theo bộ kiểm tra hiện tại.')
  if(confirm(report+'\nBổ sung các câu hỏi dưới đây? Cần duyệt lại nếu thay đổi.\n'+additions.map(q=>q.label).join('\n'))){
   f.fields.push(...additions);invalidate(f);questionFilter=0;render()
  }
 }catch(e){msg.textContent=e.message}
}
function form(){
 const f=d.features[selected]||d.features[selected=0]
 if(!f)return '<button onclick="add()">Thêm nghiệp vụ</button>'
 const qs=visible(f)
 return '<div class=workspace id=formTop><aside><button onclick="add()">＋ Thêm nghiệp vụ</button>'+
 d.features.map((v,i)=>'<button class="'+(i===selected?'on':'')+'" onclick="focusFeature('+i+')">'+esc(v.name)+'<small>'+({CONFIRMED:'Đã duyệt',NOT_APPLICABLE:'Ngoài phạm vi'}[v.status]||progress(v))+'</small></button>').join('')+'</aside><div class=panel>'+
 (f.generated&&f.status!=='CONFIRMED'?'<p class=conflict>Cấu hình đã thay đổi. Hãy tạo lại và duyệt trước khi xuất.</p>':'')+'<article><div class=row><h3>'+esc(f.name)+'</h3><span class=tag id=progress>'+progress(f)+'</span></div><small>'+esc(f.source)+'</small><p>'+esc(f.config)+'</p>'+
 '<button onclick="toggleScope()">'+(f.status==='NOT_APPLICABLE'?'Đưa vào phạm vi':'Loại khỏi phạm vi')+'</button></article>'+
 (f.status==='NOT_APPLICABLE'?'':'<div class=tools><button onclick="referenceCheck()">Soi chiếu và bổ sung checklist</button><button onclick="questionFilter=0;render()">Tất cả</button><button onclick="questionFilter=1;render()">Chưa xác nhận</button><button onclick="questionFilter=2;render()">Mâu thuẫn</button><small>Thư viện '+esc(d.libraryVersion||'cơ sở')+'</small></div>'+groups.map((g,i)=>{
 let list=qs.filter(q=>q.group===g && (questionFilter===1?!['vh','ba','na'].includes(q.state):questionFilter===2?q.state==='conflict':true))
 if(!list.length&&questionFilter>0)return ''
 if(!list.length&&i!==4)return '<article><h3>'+g+'</h3><small>Chưa có trường áp dụng</small><button onclick="extra('+i+')">＋ Thêm câu hỏi</button></article>'
 return '<article><details open><summary>'+g+'</summary>'+list.map(q=>question(f,q)).join('')+'</details>'+(i===4?'<label>Quy định riêng từ Vận hành<textarea oninput="d.features[selected].vh=this.value;invalidate(d.features[selected]);document.getElementById(\'preview\').innerHTML=\'\'">'+esc(f.vh)+'</textarea></label><button onclick="extra()">＋ Thêm câu hỏi</button>':'')+'</article>'
 }).join('')+'<div id=preview>'+preview()+'</div><div class=actions><button class=on onclick="propose()">Xem thay đổi và duyệt</button><button onclick="tab=5;render()">Soạn tài liệu</button></div>')+'</div></div>'
}
function toggleScope(){
 const f=d.features[selected],excluded=f.status==='NOT_APPLICABLE'
 invalidate(f);f.status=excluded?'SUGGESTED':'NOT_APPLICABLE';save();render()
}
function extra(group=4){
 const label=prompt('Câu hỏi cần làm rõ với VH')
 if(!label?.trim())return
 let f=d.features[selected]
 f.fields.push({id:'ba_'+Date.now(),group:groups[group],type:'text',source:'BA',label,options:[],state:'waiting',value:'',other:'',note:''})
 invalidate(f);render()
}
async function propose(){
 const f=d.features[selected],body=JSON.stringify(f)
 try{
  const x=await(await post('generate',body)).json()
  if(f!==d.features[selected]||body!==JSON.stringify(f)||tab!==1)return
  proposal=x;render()
 }catch(e){if(tab!==1||f!==d.features[selected])return;document.getElementById('preview').innerHTML='<article class=conflict>'+esc(e.message).replaceAll('\n','<br>')+'</article>'}
 document.getElementById('preview').scrollIntoView()
}
const sections={flow:'Luồng xử lý',ac:'Acceptance Criteria',rules:'Business Rules',ui:'Đặc tả giao diện'}
function preview(){
 if(!proposal)return ''
 let f=d.features[selected]
 return '<article><h3>Thay đổi dự kiến</h3><p>Phần BA soạn và mẫu đã chọn được giữ riêng. Kiểm tra nội dung trùng trước khi xuất.</p>'+
 Object.entries(sections).map(([k,label])=>{
  const before=f.generated?.[k]||'',after=proposal[k]
  if(!after&&!before)return ''
  return '<h4>'+label+'</h4>'+(before&&before!==after?'<del>'+esc(before)+'</del>':'')+'<pre>'+esc(after||'Bỏ nội dung cũ')+'</pre>'
 }).join('')+'<button class=on onclick="approve()">Xác nhận cấu hình và áp dụng</button></article>'
}
function approve(){
 const f=d.features[selected]
 if(!proposal)return
 const {approved,...generated}=proposal
 f.approved=approved;f.generated=generated;f.goal||=generated.goal;f.benefit||=generated.benefit
 f.status='CONFIRMED'
 for(const q of visible(f)){
  if(q.package)for(const t of d.tables)if(t.title==='Gói nạp')for(const r of t.rows)if(r[0]===q.package)r[3]=value(q)
 }
 for(const x of d.issues)if(x.owner===f.uid){
  x.answer=visible(f).filter(q=>x.field==='summary'||x.field===q.id).map(q=>q.label+' — '+value(q)).join('; ')
 }
 proposal=null;save();render()
 document.getElementById('formTop').scrollIntoView()
}
function queue(){
 const list=d.features.flatMap((f,i)=>f.status==='NOT_APPLICABLE'?[]:visible(f).filter(pending).map(q=>({i,f,q})))
 return '<article><h3>'+list.length+' nội dung cần làm rõ</h3>'+list.map(({i,f,q})=>'<div class="row queue"><div><small>'+esc(f.name)+' · '+esc(titles[q.state]||q.source)+'</small>'+esc(q.detail||q.label)+'</div><button onclick="focusFeature('+i+');document.getElementById(\'state'+f.fields.indexOf(q)+'\').scrollIntoView({block:\'center\'})">Trả lời</button></div>').join('')+'</article>'
}
function review(f){
 return Object.entries(sections).map(([k,l])=>f.generated?.[k]?'<h4>'+l+'</h4><pre>'+esc(f.generated[k])+'</pre>':'').join('')
}
async function migrate(x){
 if(x.formVersion===2&&x.features.every(f=>f.fields))return x
 return (await post('prepare',JSON.stringify(x))).json()
}
async function sampleOrder(path='/sample'){
 const r=await fetch(path)
 if(!r.ok)return
 d=await r.json();save();focusFeature(d.features.findIndex(f=>f.key===(path==='/sample'?13:16)))
}
function generalQuestion(x){
 const options=[
  ['Xét tổng',['Tổng nạp','Tổng tiêu']],['Xét một',['Một game','Toàn bộ game']],
  ['Trả ingame',['Quà ingame','Giftcode','Theo từng sự kiện']],
  ['Mời bạn',['Nhiệm vụ độc lập','Gộp với chia sẻ']],
  ['Xác nhận Nền tảng',['Web PC','Mobile Web','Web PC và Mobile Web']]
 ].find(([prefix])=>x.question.startsWith(prefix))?.[1]||[]
 const i=d.issues.indexOf(x)
 return '<article><b>'+esc(x.question)+'</b><small>'+esc(x.source)+'</small><div class=pills>'+
 [...options,'Khác','Chờ VH'].map(v=>'<label><input type=radio name="issue'+i+'" value="'+esc(v)+'" '+(x.choice===v?'checked':'')+' onchange="resolveIssue('+i+',this.value)">'+v+'</label>').join('')+'</div>'+
 (x.choice==='Chờ VH'?'':edit(x,'answer','Quyết định của BA / VH'))+edit(x,'note','Nguồn xác nhận hoặc lý do')+'</article>'
}
function resolveIssue(i,v){
 const x=d.issues[i]
 if(x.answer&&!confirm('Thay câu trả lời hiện tại?')){render();return}
 x.choice=v;x.answer=['Khác','Chờ VH'].includes(v)?'':v
 syncMeta(x);save();render()
}
function syncMeta(x){
 for(const k of ['Nền tảng','Bắt đầu','Kết thúc']){
  if(x.question.startsWith('Xác nhận '+k+' ')&&d.meta[k]&&['Chưa xác định','BA / VH'].includes(d.meta[k].source)){
   d.meta[k].value=x.answer;d.meta[k].source='BA / VH'
  }
 }
}
