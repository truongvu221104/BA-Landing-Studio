const UI=(()=>{
let i=0,j=0,k=0,zoom=1,img,start,mode='box',pending,busy=false,stamps=[],previous=false
const $=id=>document.getElementById(id),id=()=>crypto.randomUUID(),screens=()=>d.screens,s=()=>screens()[i],a=()=>s()?.pics[j],r=()=>s()?.rows[k]
const button=(t,f,on=false)=>`<button class="${on?'on':''}" onclick="UI.act('${f}')">${esc(t)}</button>`
const opts=(list,v)=>list.map(x=>`<option ${x===v?'selected':''}>${esc(x)}</option>`).join('')
const field=(obj,key,label,v,list)=>`<label>${label}${list?`<select onchange="UI.set('${obj}','${key}',this.value)">${opts(list,v)}</select>`:`<input value="${esc(v)}" oninput="UI.set('${obj}','${key}',this.value)">`}</label>`
const fresh=(name,links=[])=>({name,links,kind:'Section',pics:[],rows:[],questions:[],note:'',diff:'',wide:true})
const row=()=>({cells:Array(7).fill(''),source:'BA',boxes:{}})
function set(obj,key,v){
 const target=obj==='s'?s():obj==='a'?a():obj.startsWith('q')?s().questions[+obj.slice(1)]:s().rows[+obj].cells
 target[key]=v;delete s().stamp;save()
 if($('status'+i))$('status'+i).textContent='Cần duyệt'
}
let packing=false
async function zip(){
 if(packing)return
 packing=true
 try{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(await (await post('pack')).blob());link.download='BA-Project.zip';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),30000)
 msg.textContent='Đã tạo ZIP kèm ảnh.'
 }catch(e){msg.textContent='Không lưu được ZIP. Hãy kiểm tra kết nối và thử lại. '+e.message}finally{packing=false}
}
function status(x,n){
 return x.skip?'Không áp dụng':x.stamp?(stamps[n]===x.stamp?'✓ Đã xác nhận':'Cần cập nhật'):x.questions.some(q=>!q.answer)||x.rows.some(y=>y.pending)?'Cần làm rõ':x.rows.length?'Chờ xác nhận':x.pics.length?'Đã có ảnh':'Chưa có ảnh'
}
function show(){
 d.screens??=[]
 if(i>=screens().length)i=0
 if(!a())j=0
 if(!r())k=0
 const x=s(),p=a()
 if(pending?.screen!==x)pending=null
 const head=`<div class=row>${button('＋ Thêm giao diện','add',true)}${button('Đề xuất từ US','suggest')}${button('Nhập mẫu giao diện','import')}${button('Lưu ZIP kèm ảnh','zip')}<small>${screens().length} giao diện</small></div>`
 page.insertAdjacentHTML('beforeend',head)
 if(!x){page.insertAdjacentHTML('beforeend','<article><h3>Chia Landing thành từng phần</h3><p>Thêm trang, section hoặc popup. Dán ảnh bằng Ctrl + V hoặc nhập đặc tả thủ công.</p></article>');return}
 
 page.insertAdjacentHTML('beforeend',`
 <div id=studio><article><b>Danh sách</b><input placeholder="Tìm giao diện" oninput="UI.filter(this.value)">
 <div id=screenList>${screens().map((v,n)=>`<button style="width:100%;text-align:left" class="${n===i?'on':''}" onclick="UI.act('screen:${n}')">${n+1}. ${esc(v.name)}<small id=status${n}>${status(v,n)}</small></button>`).join('')}</div>
 ${button('↑','up')}${button('↓','down')}${button('Tách','split')}${button('Gộp…','merge')}${button('Sao chép','copy')}${button('Lưu mẫu','keep')}${button('Xóa','delete')}</article>
 <article id=drop><h3>Ảnh thiết kế</h3><p>Kéo ảnh vào đây hoặc Ctrl + V · PNG, JPG, WebP</p>
 <label class=btn>＋ Chọn ảnh<input hidden type=file accept="image/png,image/jpeg,image/webp" multiple onchange="UI.upload(this.files)"></label>
 ${x.pics.map((v,n)=>button((n+1)+' · '+v.platform+' · '+v.state,'pic:'+n,n===j)).join('')}
 ${p?`<div class=row>${field('a','platform','Nền tảng',p.platform,['Web PC','Mobile Web','Chung'])}<label>Trạng thái<input list=states value="${esc(p.state)}" oninput="UI.set('a','state',this.value)"></label><datalist id=states>${opts(['Mặc định','Chưa đăng nhập','Đã đăng nhập','Có thể nhận','Đã nhận','Chưa đủ điều kiện','Đủ điều kiện','Hết lượt','Hết quà','Kết thúc','Lỗi hệ thống'])}</datalist></div>
 <div id=stage><canvas id=plan></canvas></div>
 ${button('−','minus')}${button('+','plus')}${button('Vẽ vùng '+(k+1),'box',mode==='box')}${button('Di chuyển','move',mode==='move')}${button('Cắt bản sao','crop',mode==='crop')}${button('Bỏ vùng','unbox')}
 <small>Chọn dòng phía dưới, kéo trên ảnh để vẽ lại kích thước. Kéo trong vùng ở chế độ di chuyển.</small>
 <label class=btn>Thay ảnh<input type=file hidden accept="image/*" onchange="UI.upload(this.files,true)"></label>
 ${button('←','left')}${button('→','right')}${button('Xóa ảnh','remove')}
 ${p.history.length?button('Xem bản trước','old',previous)+button('So sánh V1/V2','compare'):''}
 ${previous&&p.history.length?`<img style="width:100%" src="/asset/${esc(p.history.at(-1))}">`:''}`:''}</article>
 <article>${field('s','name','Tên giao diện',x.name)}${field('s','kind','Loại',x.kind,['Page','Section','Popup','Thông báo'])}
 <details><summary>Liên kết US (${x.links.length})</summary>${d.features.map((f,n)=>`<label><input type=checkbox ${x.links.includes(f.uid)?'checked':''} onchange="UI.act('link:${n}')"> ${esc(f.name)}</label>`).join('')}</details>
 <label>Ghi chú cho AI / lý do thiếu ảnh<textarea oninput="UI.set('s','note',this.value)">${esc(x.note)}</textarea></label>
 ${button(busy?'Đang phân tích…':'Phân tích AI · PC / Mobile','ai',true)}
 ${button(x.skip?'Đưa vào phạm vi':'Không áp dụng','skip')}${button('Duyệt giao diện','sign',true)}
 <small>${esc(x.usage)}</small></article></div>
 <section class=spec>${preview()}
 <article><h3>Đối chiếu và làm rõ</h3><label>Khác biệt nền tảng / phiên bản<textarea oninput="UI.set('s','diff',this.value)">${esc(x.diff)}</textarea></label>
 ${x.questions.map((q,n)=>`<p><b>${esc(q.text)}</b> ${button('Xóa','delq:'+n)}</p>${[...q.options,'Khác','Chờ VH'].map((v,m)=>button(v,'answer:'+n+':'+m,q.answer===v)).join('')}<input id=q${n} placeholder="Chờ VH · nhập câu trả lời" value="${esc(q.answer)}" oninput="UI.set('q${n}','answer',this.value)">`).join('')}
 ${button('＋ Câu hỏi','ask')}</article>
 <div class=row><h3>Đặc tả · ${x.rows.length} thành phần</h3>${button('＋ Thêm dòng','row',true)}${button('Word '+(x.wide?'8':'5')+' cột','wide')}${button('Lấy mẫu từ US','template')}</div>
 ${x.rows.map((y,n)=>`<article id=line${n} class="${n===k?'active':''}"><div class=row>${button('Vùng '+(n+1),'line:'+n,n===k)}<mark>${esc(y.source)}</mark>${button(y.lock?'Mở khóa':'Khóa','lock:'+n)}${y.pending?button('Đã kiểm tra','clear:'+n):''}${button('Xóa dòng','del:'+n)}</div>
 <fieldset style="border:0;padding:0" ${y.lock?'disabled':''}><div class=cells>${['Tên trường','Loại','Định dạng','Độ dài','Mặc định','Tham chiếu'].map((t,m)=>field(String(n),m,t,y.cells[m])).join('')}</div>
 <label>Mô tả<textarea oninput="UI.set('${n}','6',this.value)">${esc(y.cells[6])}</textarea></label>
 ${['Phân tích lại','Chi tiết hơn','Rút gọn','Bổ sung ngoại lệ','Đối chiếu nghiệp vụ'].map((t,m)=>button(t,'rewrite:'+n+':'+m)).join('')}</fieldset></article>`).join('')}</section>`)
 $('drop').ondragover=e=>e.preventDefault()
 $('drop').ondrop=e=>{e.preventDefault();upload(e.dataTransfer.files)}
 if(p)loadImage(p)
 const before=JSON.stringify(d)
 if(screens().some(v=>v.stamp))post('stamps',before).then(res=>res.json()).then(v=>{if(tab===6&&before===JSON.stringify(d)){stamps=v;screens().forEach((t,n)=>{$('status'+n).textContent=status(t,n)})}})
}
function filter(q){for(const b of $('screenList').children)b.hidden=!b.textContent.toLowerCase().includes(q.toLowerCase())}
async function upload(files,replace=false){
 const x=s(),p=a()
 for(const file of Array.from(files)){
 let hash
 try{hash=await(await post('photo',file)).json()}catch(e){render();msg.textContent=e.message;return}
 if(!d?.screens||s()!==x||tab!==6||replace&&a()!==p)return
 if(replace){
 if(hash!==p.hash){p.history.push(p.hash);p.hash=hash;for(const y of x.rows){if(y.boxes[p.id])delete y.boxes[p.id];y.pending=true}}
 }else{j=x.pics.push({id:id(),hash,history:[],platform:p?.platform||'Web PC',state:'Mặc định'})-1}
 save()
 }
 render()
}
document.addEventListener('paste',e=>{if(tab===6&&s()&&e.clipboardData.files.length){e.preventDefault();upload(e.clipboardData.files)}})
function loadImage(p){
 const c=$('plan'),image=new Image()
 img=image
 image.onload=()=>{
 if(img!==image||$('plan')!==c||tab!==6||a()!==p)return
 c.width=image.width;c.height=image.height
 draw()
 }
 image.src='/asset/'+p.hash
 const point=e=>{const b=c.getBoundingClientRect();return [e.clientX-b.left,e.clientY-b.top].map((v,n)=>Math.max(0,Math.min(1000,Math.round(1000*v/(n?b.height:b.width)))))}
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);start=point(e)}
 c.onpointermove=e=>{if(start&&mode!=='move')draw(rect(start,point(e)))}
 c.onpointercancel=()=>{start=null;draw()}
 c.onpointerup=e=>{
 if(!start)return
 const end=point(e),box=rect(start,end),[x,y]=start;start=null
 const hit=s().rows.findIndex(v=>{const b=v.boxes[p.id];return b&&x>=b[0]&&x<=b[2]&&y>=b[1]&&y<=b[3]})
 if(Math.abs(end[0]-x)+Math.abs(end[1]-y)<6){if(hit>=0){k=hit;render();$('line'+k).scrollIntoView({block:'center'})}else draw();return}
 if(mode==='move'){
 if(hit<0||s().rows[hit].lock)return
 k=hit;const b=r().boxes[p.id],dx=Math.max(-b[0],Math.min(1000-b[2],end[0]-x)),dy=Math.max(-b[1],Math.min(1000-b[3],end[1]-y))
 r().boxes[p.id]=b.map((v,n)=>v+(n%2?dy:dx))
 }else if(box[2]-box[0]<2||box[3]-box[1]<2){draw();return}
 else if(mode==='crop'){
 const t=document.createElement('canvas')
 t.width=(box[2]-box[0])*c.width/1000;t.height=(box[3]-box[1])*c.height/1000
 t.getContext('2d').drawImage(img,-box[0]*c.width/1000,-box[1]*c.height/1000)
 mode='box';t.toBlob(b=>upload([b]));return
 }else{
 if(!r())k=s().rows.push(row())-1
 if(r().lock){draw();return}
 r().boxes[p.id]=box
 }
 save();render()
 }
}
function rect([x,y],[u,v]){return [Math.min(x,u),Math.min(y,v),Math.max(x,u),Math.max(y,v)]}
function draw(temp){
 const c=$('plan'),g=c.getContext('2d'),w=c.width,h=c.height,t=Math.max(12,w/37)
 c.style.width=zoom*100+'%';g.drawImage(img,0,0)
 function box(b,n){
 if(!b)return
 const [x,y,u,v]=b.map((z,m)=>z*(m%2?h:w)/1000)
 g.strokeStyle=g.fillStyle=n===k?'#087467':'#d62639';g.lineWidth=t/7;g.strokeRect(x,y,u-x,v-y)
 g.fillRect(x,y,t*1.9,t*1.25);g.fillStyle='white';g.font='bold '+t+'px sans-serif';g.fillText(n+1,x+t*.2,y+t)
 }
 s().rows.forEach((v,n)=>box(v.boxes[a().id],n));box(temp,k)
}
function preview(){
 if(!pending)return ''
 const v=pending.data
 return `<article><h3>Đề xuất · kiểm tra trước khi áp dụng</h3><small>${esc(pending.usage)}</small><p>${esc(v.diff)}</p>${v.rows.map((y,n)=>`<label><input type=checkbox id=take${n} checked> ${esc(y.change)} · ${esc(y.cells.join(' · '))}</label>`).join('')}
 ${v.questions.map(q=>'<p>'+esc(q.text)+'</p>').join('')}
 <p>Dòng trùng tên sẽ được cập nhật trừ dòng khóa. Dòng mới được thêm cuối.</p>${button('Áp dụng lựa chọn','apply',true)}${button('Bỏ đề xuất','cancel')}</article>`
}
async function ai(command,n,m){
 if(!StudioAI.paid())return StudioAI.run('work')
 const x=s(),p=a(),target=command==='rewrite'?x.rows[n]:null
 if(!p)return alert('Cần ảnh thiết kế')
 if(busy||target?.lock)return
 const images=(command==='compare'?[{...p,hash:p.history.at(-1),id:'old',state:'Bản cũ'},p]:x.pics).map(({id,hash,state,platform})=>({id,hash,state,platform}))
 const context=d.features.filter(f=>x.links.includes(f.uid)).map(f=>({name:f.name,order:f.config,source:f.source,rules:f.rules,ac:f.ac,vh:f.vh,generated:f.generated&&f.status==='CONFIRMED'?{ac:f.generated.ac,rules:f.generated.rules}:undefined,choices:visible(f).map(q=>[q.label,q.state,Array.isArray(q.value)?q.value.map(o=>o==='Khác'?q.other:o):q.value==='Khác'?q.other:q.value,q.note]),sample:f.ui}))
 const task=target?['Phân tích lại','Chi tiết hơn','Rút gọn','Bổ sung ngoại lệ','Đối chiếu nghiệp vụ'][m]:command==='compare'?'So sánh bản cũ với mới theo tên dòng, change dùng thêm/sửa/xóa/giữ':'Phân tích và đối chiếu các nền tảng'
 if(target&&Object.keys(target.boxes).length){
 const selected=images.filter(b=>target.boxes[b.id]);if(selected.length)images.splice(0,images.length,...selected)
 }
 const body={task,images,context,name:x.name,kind:x.kind,note:x.note,project:d.meta['Tên'].value,answers:x.questions,target,rows:command==='compare'?x.rows:undefined}
 const initial=JSON.stringify(d)
 let estimate
 try{estimate=await(await post('estimate',JSON.stringify(body))).json()}catch(e){return alert(e.message)}
 if(tab!==6||s()!==x||initial!==JSON.stringify(d)||busy)return
 if(!estimate.cached&&!confirm(estimate.message+' Gửi '+images.length+' ảnh cùng ngữ cảnh liên quan đến OpenAI? Có thể tính phí API.'))return
 const before=JSON.stringify(d);busy=true;render()
 try{
 const data=await(await post('vision',JSON.stringify(body))).json()
 if(before!==JSON.stringify(d)||s()!==x||tab!==6)return alert('Dự án đã thay đổi, bỏ qua phản hồi cũ.')
 const usage=data.model+' · '+(data.cached?'Dùng lại kết quả':data.tokens+' token'+(data.cost!=null?' · $'+data.cost.toFixed(5):''))
 pending={screen:x,data,target,usage,before:JSON.stringify(d)}
 save()
 }catch(e){alert(e.message)}finally{busy=false;render()}
}
async function act(code){
 const [cmd,u,v]=code.split(':'),n=+u,m=+v,x=s(),p=a(),all=screens()
 const other=()=>all[Number(prompt('Nhập số thứ tự giao diện cần gộp vào phần hiện tại'))-1]
 switch(cmd){
 case 'zip':return zip()
 case 'add':{const name=prompt('Tên giao diện');if(!name)return;i=all.push(fresh(name))-1;j=k=0;break}
 case 'keep':{
 const templates=JSON.parse(localStorage.screenLibrary||'[]')
 templates.push({...fresh(x.name),kind:x.kind,rows:x.rows.map(y=>({...row(),cells:y.cells,source:'Mẫu · '+x.name,pending:true}))})
 localStorage.screenLibrary=JSON.stringify(templates);globalThis.Shared?.schedule();alert('Đã lưu cấu trúc và mô tả, không lưu ảnh.');break}
 case 'import':{
 const templates=JSON.parse(localStorage.screenLibrary||'[]')
 if(!templates.length)return alert('Chọn Lưu mẫu tại một giao diện trước.')
 const t=templates[Number(prompt(templates.map((v,n)=>(n+1)+'. '+v.name).join('\n')))-1]
 if(t)i=all.push(t)-1
 break}
 case 'suggest':
 for(const f of d.features)if(f.status!=='NOT_APPLICABLE'&&!all.some(t=>t.links.includes(f.uid))){
 const t=fresh(f.name,[f.uid]);t.kind=/lịch sử|thể lệ|đăng ký nhân vật/i.test(f.name)?'Popup':/xem landing/i.test(f.name)?'Page':'Section';all.push(t)}
 break
 case 'screen':i=n;j=k=0;zoom=1;previous=false;break
 case 'pic':j=n;previous=false;zoom=1;break
 case 'link':{const uid=d.features[n].uid;x.links=x.links.includes(uid)?x.links.filter(z=>z!==uid):x.links.concat(uid);break}
 case 'up':case 'down':{const to=i+(cmd==='up'?-1:1);if(all[to]){all.splice(i,1);all.splice(to,0,x);i=to}break}
 case 'left':case 'right':{const to=j+(cmd==='left'?-1:1);if(x.pics[to]){x.pics.splice(j,1);x.pics.splice(to,0,p);j=to}break}
 case 'delete':if(confirm('Xóa giao diện này?')){all.splice(i,1);i=j=k=0}break
 case 'split':case 'copy':{
 const t=structuredClone(x);t.name+=' · bản sao';delete t.stamp
 if(cmd==='split'){
 if(!r()||r().lock)return alert('Chọn một dòng chưa khóa để tách.')
 t.rows=x.rows.splice(k,1);t.questions=[];k=0
 }
 for(const b of t.pics){const old=b.id;b.id=id();for(const y of t.rows){if(y.boxes[old])y.boxes[b.id]=y.boxes[old];delete y.boxes[old]}}
 i=all.push(t)-1;break}
 case 'merge':{const t=other();if(!t||t===x||!confirm('Gộp '+t.name+'?'))return
 for(const key of ['pics','rows','questions'])x[key].push(...t[key])
 x.links=[...new Set([...x.links,...t.links])];x.note+=' '+t.note;x.diff+=' '+t.diff;all.splice(all.indexOf(t),1);i=all.indexOf(x);break}
 case 'skip':x.skip=!x.skip;delete x.stamp;break
 case 'remove':if(confirm('Xóa ảnh đang xem?')){x.pics.splice(j,1);for(const y of x.rows)delete y.boxes[p.id];j=0}break
 case 'old':previous=!previous;break
 case 'plus':zoom=Math.min(5,zoom+.5);break
 case 'minus':zoom=Math.max(.5,zoom-.5);break
 case 'box':case 'move':case 'crop':mode=cmd;break
 case 'unbox':if(r()&&!r().lock)delete r().boxes[p.id];break
 case 'row':k=x.rows.push(row())-1;break
 case 'line':k=n;j=x.pics.findIndex(b=>x.rows[n].boxes[b.id]);if(j<0)j=0;break
 case 'del':if(!x.rows[n].lock&&confirm('Xóa dòng?'))x.rows.splice(n,1);break
 case 'lock':x.rows[n].lock=!x.rows[n].lock;break
 case 'clear':delete x.rows[n].pending;break
 case 'wide':x.wide=!x.wide;break
 case 'ask':{const text=prompt('Câu hỏi cho VH');if(text)x.questions.push({text,options:[],answer:''});break}
 case 'delq':if(confirm('Bỏ câu hỏi?'))x.questions.splice(n,1);break
 case 'answer':{const q=x.questions[n];q.answer=q.options[m]||'';save();render();$('q'+n).focus();return}
 case 'template':{
 const lines=d.features.filter(f=>x.links.includes(f.uid)).flatMap(f=>[f.ui,f.generated?.ui]).filter(Boolean).join('\n').split('\n').filter(Boolean)
 if(!lines.length)return alert('Chưa có mẫu UI. Liên kết US hoặc áp dụng mẫu tại Đối chiếu.')
 for(const line of lines){const [name,fmt,desc,note]=line.split('|')
 if(!x.rows.some(y=>y.cells[0]===name))x.rows.push({...row(),cells:[name,'',fmt||'','','','',[desc,note].filter(Boolean).join(' ')],source:'Mẫu US',pending:true})}
 break}
 case 'compare':case 'ai':case 'rewrite':return ai(cmd,n,m)
 case 'cancel':pending=null;break
 case 'apply':{
 if(pending.before!==JSON.stringify(d))return alert('Dữ liệu đã đổi. Hãy phân tích lại.')
 const {data,target}=pending
 if(x.stamp&&!confirm('Áp dụng thay đổi vào giao diện đã duyệt? Cần duyệt lại.'))return
 x.usage=pending.usage
 data.rows.forEach((y,b)=>{
 if(!$('take'+b).checked)return
 const same=x.rows.filter(z=>z.cells[0]===y.cells[0])
 const repeated=data.rows.filter(z=>z.cells[0]===y.cells[0]).length>1
 const matches=same.filter(z=>Object.entries(y.boxes||{}).some(([id,box])=>JSON.stringify(z.boxes[id])===JSON.stringify(box)))
 const old=target||(matches.length===1?matches[0]:!repeated&&same.length===1?same[0]:null)
 if(old?.lock||y.change==='giữ'||(target&&b>0))return
 if(y.change==='xóa'){if(old)x.rows.splice(x.rows.indexOf(old),1);return}
 const next={cells:y.cells,boxes:{...old?.boxes,...(target?{}:y.boxes)},source:'AI · '+(y.source||'Cần xác minh')}
 if(old)Object.assign(old,next);else x.rows.push(next)
 })
 if(data.diff&&!target)x.diff=data.diff
 for(const q of data.questions)if(!x.questions.some(z=>z.text===q.text))x.questions.push(q)
 pending=null;break}
 case 'sign':{
 if(pending)return alert('Áp dụng hoặc bỏ đề xuất trước khi duyệt.')
 if(x.skip)return alert('Giao diện đang ngoài phạm vi')
 const before=JSON.stringify(d)
 try{const stamp=await(await post('sign',before,{Screen:String(i)})).json()
 if(before!==JSON.stringify(d))return
 x.stamp=stamp;stamps[i]=stamp
 }catch(e){alert(e.message);return}
 break}
 }
 save();render()
 if(cmd==='line')$('drop').scrollIntoView({block:'center'})
 if(cmd==='row')$('line'+k).scrollIntoView({block:'center'})
}
return {show,set,act,upload,zip,filter}
})()
