globalThis.Shared = (() => {
  const terms={scope:'Phạm vi',variants:'Biến thể',rules:'Quy tắc',preconditions:'Điều kiện trước',trigger:'Sự kiện kích hoạt',mainFlow:'Luồng chính',alternatives:'Luồng thay thế',exceptions:'Ngoại lệ',rewards:'Phần thưởng',questions:'Câu hỏi'}
  const screens=['Tổng quan','Tài liệu mẫu','Kho tri thức','Bộ soi chiếu','Đóng góp','Quản lý','Lịch sử','Cấu hình']
  const labels={project:'Mã dự án',title:'Tên dự án',game:'Game',landing:'Loại Landing',version:'Phiên bản',lark:'Link Lark Docs',contributor:'Người đóng góp',date:'Ngày hoàn thiện',status:'Trạng thái',notes:'Ghi chú'}
  const keys=['order','previous','screenLibrary','custom']
  let state, view=0, doc, inbox, timer, busy=false, dirty=false
  const el=id=>document.getElementById(id)
  const button=(op,title,id='',on=false)=>`<button type="button" class="${on?'on':''}" data-op="${op}" data-id="${esc(id)}">${esc(title)}</button>`
  const empty='<p>Chưa có dữ liệu.</p>'
  const details=(title,body)=>`<details><summary>${esc(title)}</summary>${body}</details>`
  const pretty=x=>`<pre>${esc(JSON.stringify(x,null,2))}</pre>`
  const options=(list,v)=>list.map(o=>`<option ${o===v?'selected':''}>${esc(o)}</option>`).join('')
  const input=(k,v='',type='text')=>`<input name="${k}" type="${type}" value="${esc(v)}">`
  const snapshot=()=>Object.fromEntries(keys.filter(k=>localStorage[k]!=null).map(k=>[k,localStorage[k]]))
  async function call(op,args={},route='/shared'){
    const r=await fetch(route,{method:'POST',headers:['ai','advice','metadata'].includes(op)?StudioAI.apiHeaders():{},body:JSON.stringify(route==='/local'?args:{op,...args}),signal:AbortSignal.timeout(['ai','advice','metadata'].includes(op)?245000:30000)})
    const data=await r.json()
    if(!r.ok)throw Error(data)
    return data
  }
  function badge(message){
    if(el('sharedStatus'))el('sharedStatus').textContent=message||`${state.online?'Đã kết nối':'Ngoại tuyến'} · v${state.local?.version||'—'}`
  }
  async function backup(){
    const data=snapshot()
    if(Object.keys(data).length)await call('',data,'/local')
  }
  function schedule(){
    clearTimeout(timer)
    timer=setTimeout(()=>backup().catch(()=>badge('Chưa sao lưu được dự án')),1500)
  }
  async function start(){
    try{
      await backup()
      state=await call('state')
      badge()
      if(state.settings.path&&state.settings.startup){
        badge('Đang đồng bộ…')
        call('sync').then(s=>{state=s;badge();if(tab===7&&view===0)render()}).catch(e=>badge('Ngoại tuyến · '+e.message))
      }
    }catch(e){badge('Lỗi lưu cục bộ · '+e.message);if(d&&d.formVersion!==2)throw e}
  }
  function overview(){
    const m=state.local
    const metrics=[['Lượt gọi AI trong phiên',state.usage.calls],['Token đã báo cáo',state.usage.tokens],['Phiên bản cục bộ',m?.version||'—'],['Bản dùng chung',state.remote||'—'],['Tài liệu',state.records.length],['Nhóm',new Set(state.items.map(x=>x.category)).size],['Tri thức',state.items.length],['Biến thể',state.items.filter(x=>x.classification==='Variant').length],['Tiêu chí',new Set(state.items.map(x=>x.question)).size],['Hàng đợi',state.queue.filter(x=>!state.records.some(r=>r.id===x.id)).length]]
    return `<p>${esc(state.settings.path||'Chưa kết nối thư mục')} · ${state.online?'Trực tuyến':'Ngoại tuyến'}</p>
      <div class="kg-grid">${metrics.map(([k,v])=>`<article><small>${k}</small><h2>${esc(v)}</h2></article>`).join('')}</div>
      <p>${state.last?'Lần đồng bộ gần nhất '+new Date(state.last.at).toLocaleString('vi-VN')+' · '+state.last.count+' tệp mới':'Chưa đồng bộ'}</p>
      ${button('sync','Đồng bộ thư viện','',true)} ${button('nav','Cấu hình chia sẻ',7)}
      <h3>Thay đổi gần đây</h3>${history(3)}`
  }
  function history(limit){
    return state.history.slice(0,limit).map(x=>details('v'+x.version+' · '+x.change+' · '+x.publisher,pretty(x)+(x.version<state.local.version?button('rollback','Khôi phục thành bản mới',x.key):''))).join('')||empty
  }
  function catalogue(){
    const data=view===1?state.records:state.items
    return `<input placeholder="Tìm tên, game, loại Landing, chức năng, mã nguồn…" oninput="Shared.filter(this.value)">
      ${view===1?button('nav','Nhập tài liệu đã hoàn thiện',4):''}
      <div id="kgResults">${data.map(x=>{
        if(view===1)return details(x.meta.project+' · '+x.meta.title+' · '+x.meta.game+' · '+x.meta.landing+' · v'+x.meta.version,
          (x.hasDoc?button('download','Tải DOCX đã duyệt',x.id):'')+(/^https:\/\//.test(x.meta.lark)?`<a rel="noopener noreferrer" target="_blank" href="${esc(x.meta.lark)}">Mở Lark</a>`:'')+pretty(x.meta)+x.items.map(i=>details(i.name,pretty(i.source))).join(''))
        if(view===2)return details(x.category+' · '+x.kind+' · '+x.name+' · v'+x.version,pretty(x))
        return details(x.category+' · '+x.question,`<p>${esc(x.description)}</p><small>${esc(x.type)} · ${esc(x.when?.join(' = ')||'Luôn áp dụng trong nhóm')} · ${esc(x.source.project)}</small>`+
          (x.options.length?`<select>${options(x.options)}</select>`:input('preview','',['date','number','time'].includes(x.type)?x.type:'text')))
      }).join('')||empty}</div>`
  }
  function filter(s){
    for(const row of el('kgResults').children)row.hidden=!row.textContent.toLowerCase().includes(s.toLowerCase())
  }
  function contribution(){
    if(doc)return review()
    return `<h3>Nhập tài liệu đã hoàn thiện</h3><form id="kgImport" class="kg-grid">
      ${Object.entries(labels).map(([k,l])=>`<label>${l}${['project','title','version','contributor'].includes(k)?' *':''}${input(k,k==='contributor'?state.settings.name:'',k==='date'?'date':'text')}</label>`).join('')}
      ${Object.entries({doc:'Bản cuối DOCX *',initial:'Bản đầu DOCX',order:'Order XLSX',reference:'Tham chiếu DOCX'}).map(([k,l])=>`<label>${l}<input name="${k}" type="file" accept=".${k==='order'?'xlsx':'docx'}"></label>`).join('')}</form>
      ${button('import','Đọc tài liệu','',true)+button('metadata','AI đề xuất metadata')}
      <h3>Tài liệu riêng</h3>${state.docs.map(x=>button('open',x.meta.title+' · '+x.meta.version+' · '+x.status,x.id)).join('')||empty}
      <h3>Hàng đợi cục bộ</h3>${state.queue.map(r=>details(r.meta.project+' · '+r.meta.title+' · v'+r.base,
        (state.records.some(x=>x.id===r.id)?'Đã phát hành':button('send','Gửi đóng góp',r.id))+pretty(r))).join('')||empty}`
  }
  function review(){
    const blocks=new Map(doc.blocks.map(b=>[b.at,b]))
    return `${button('close','← Danh sách')} <h3>${esc(doc.meta.title)} · v${esc(doc.meta.version)}</h3>
      ${doc.warnings.map(esc).join('<br>')}${details('Nội dung gốc',pretty(doc.blocks))}${details('So sánh và đề xuất · '+doc.diffs.length,pretty(doc.diffs))}
      <p>Chọn các đoạn để phân tích bằng AI hoặc duyệt hàng loạt. Chỉ mục được chấp nhận mới vào hàng đợi.</p>
      <select id="kgTask"><option value="classification">Phân loại chức năng</option><option value="matching">Đối chiếu tri thức</option><option value="gap">Tìm thông tin thiếu</option><option value="conflict">Tìm mâu thuẫn</option><option value="question">Đề xuất câu hỏi</option><option value="comparison">So sánh bản đầu và cuối</option><option value="improvement">Đề xuất cải tiến</option></select>
      ${button('advice','Xin gợi ý AI cho đoạn đã chọn')}${doc.advice?details('Đề xuất AI cần BA xem xét',pretty(doc.advice)):''}
      <label><input type="checkbox" id="kgInclude"> Đính kèm toàn bộ DOCX cuối (tối đa 30 MB). Chỉ chọn khi đã được phép chia sẻ cả ảnh và metadata.</label>
      <div class="kg-tools">${button('ai','Phân tích đoạn đã chọn')+button('bulk','Chấp nhận mục đã chọn','accept')+button('bulk','Từ chối mục đã chọn','reject')+button('draft','Lưu nháp')+button('contribute','Tạo đóng góp','',true)}</div>
      ${doc.usage?pretty(doc.usage):''}
      ${doc.items.map((x,i)=>{
        const [status,old]=doc.matches[i]
        return `<section class="question" data-row="${i}"><label><input type="checkbox" class="kg-pick"> ${esc(x.at)} · ${esc(x.origin)} · ${esc(status)}</label>
        <select name="decision">${Object.entries({'':'Chờ duyệt',accept:'Chấp nhận',reject:'Từ chối',variant:'Tạo biến thể',replace:'Cập nhật mục tương tự',unclear:'Chưa rõ'}).map(([k,l])=>`<option value="${k}" ${k===x.decision?'selected':''}>${l}</option>`).join('')}</select>
        ${details(x.name,`<p>Gốc · ${esc(blocks.get(x.at)?.text)}</p><p>Thư viện · ${esc(old?.description||'Chưa có')}</p>
        <div class="kg-grid"><label>Tên${input('name',x.name)}</label><label>Nhóm chức năng${input('category',x.category)}</label><label>Loại<select name="kind">${options(state.kinds,x.kind)}</select></label></div>
        <label>Mô tả<textarea name="description">${esc(x.description)}</textarea></label><label>Câu hỏi soi chiếu${input('question',x.question)}</label>
        <div class="kg-grid"><label>Kiểu<select name="type">${options(state.types,x.type)}</select></label><label>Lựa chọn, cách bằng |${input('options',x.options.join('|'))}</label><label>Điều kiện mã trường|giá trị${input('when',x.when?.join('|'))}</label></div>
        ${details('Chi tiết nghiệp vụ',state.extra.map(k=>`<label>${terms[k]}${input(k,x[k])}</label>`).join(''))}`)}</section>`
      }).join('')}`
  }
  function management(){
    return button('inbox','Tải danh sách đóng góp')+(inbox?.map(({record:r,status,hash})=>details(r.meta.project+' · '+r.meta.contributor+' · '+status,
      (r.hasDoc?button('previewDoc','Tải DOCX để kiểm tra',hash):'')+r.items.map(x=>details(x.name,pretty({before:state.items.find(y=>y.id===x.id||y.category===x.category),after:x}))).join('')+pretty(r.meta)+
      (status==='Pending Review'?button('approve','Duyệt',hash)+button('reject','Từ chối',hash):status==='Approved'?button('publish','Phát hành',hash)+button('reject','Từ chối',hash):''))).join('')||empty)
  }
  function settings(){
    const s=state.settings
    return `<form id="kgConfig"><label>Thư mục dùng chung (đường dẫn tuyệt đối)${input('path',s.path)}</label><label>Tên BA${input('name',s.name)}</label>
      <label><input type="checkbox" name="startup" ${s.startup?'checked':''}> Đồng bộ khi mở ứng dụng</label></form>
      ${button('test','Kiểm tra quyền')+button('connect','Kết nối và lưu','',true)+button('init','Khởi tạo thư mục trống')+button('disconnect','Ngắt kết nối')}
      <h3>Bản sao thư viện</h3>${button('export','Xuất cache ZIP')+button('backup','Sao lưu bản dùng chung')}
      <input type="file" id="kgZip" accept=".zip">${button('restore','Nhập ZIP vào cache và ngắt kết nối')+button('seed','Khôi phục ZIP vào đường dẫn mới')}
      <h3>Dữ liệu riêng</h3><p>ZIP dự án trong mục Xuất tài liệu bao gồm ảnh. Bản JSON dưới đây lưu dữ liệu trình duyệt riêng, không chứa tệp ảnh.</p>
      ${button('personal','Sao lưu trình duyệt')}<input type="file" id="kgLocal" accept=".json">${button('recover','Phục hồi trình duyệt')}`
  }
  function render(){
    if(!state)return
    tab=7
    page.innerHTML=`<div id="kg"><div class="row"><h2>Thư viện nghiệp vụ</h2>${button('exit','← Dự án')+button('legacy','Mẫu cá nhân')}</div>
      <div class="kg-tools">${screens.map((s,i)=>button('nav',s,i,i===view)).join('')}</div>
      <article><h2>${screens[view]}</h2><div id="kgMessage" role="status"></div>${[overview,catalogue,catalogue,catalogue,contribution,management,()=>history(),settings][view]()}</article></div>`
    el('kg').onclick=event=>{const b=event.target.closest('[data-op]');if(b)act(b.dataset.op,b.dataset.id)}
    el('kg').oninput=e=>{if(!e.target.closest('[data-row]'))return; dirty=true}
    badge()
  }
  function download(name,blob){
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob);a.download=name;a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),10000)
  }
  async function file(f){
    if(!f?.size)return ''
    if(f.size>60000000)throw Error('Tệp vượt 60 MB')
    return new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=no;r.readAsDataURL(f)})
  }
  function collect(){
    const selected=[]
    for(const row of document.querySelectorAll('[data-row]')){
      const x=doc.items[row.dataset.row]
      x.comparedId=doc.matches[row.dataset.row]?.[1]?.id
      if(row.querySelector('.kg-pick').checked)selected.push(x.at)
      for(const e of row.querySelectorAll('[name]')){
        const v=e.value.trim()
        if(e.name==='description'&&v!==x.description)x.origin='BA'
        x[e.name]=['options','when'].includes(e.name)?(v?v.split('|').map(s=>s.trim()):e.name==='when'?null:[]):v
      }
    }
    return selected
  }
  async function act(op,id){
    if(busy)return
    const message=el('kgMessage')
    try{
      busy=true
      let args={id,hash:id,key:id,version:state.local?.version}
      if(['exit','legacy','nav','close'].includes(op)){
        if(dirty&&!confirm('Bỏ thay đổi chưa lưu?'))return
        dirty=false;doc=null
        if(op==='exit'||op==='legacy'){tab=op==='exit'?0:2;globalThis.render();return}
        view=op==='close'?4:Number(id);render();return
      }
      if(op==='bulk'){
        for(const e of document.querySelectorAll('.kg-pick:checked'))e.closest('section').querySelector('select').value=id
        dirty=true;return
      }
      if(['approve','reject','publish','rollback','restore','disconnect','init','connect','seed','recover','contribute'].includes(op)&&!confirm('Xác nhận thao tác này?'))return
      if(op==='send'&&!confirm('Gửi metadata, ghi chú, trích đoạn đã duyệt và DOCX nếu đã đính kèm vào thư mục chung? Kiểm tra thông tin riêng trước khi gửi.'))return
      if(['ai','advice','metadata'].includes(op)&&!StudioAI.paid())return StudioAI.run('settings')
      if(['ai','advice'].includes(op)&&!confirm('Gửi các đoạn đã chọn và trích đoạn đối chiếu liên quan đến OpenAI để phân tích?'))return
      if(op==='metadata'){
        if(!confirm('Gửi tối đa 10 đoạn đầu của DOCX đến OpenAI để đề xuất metadata?'))return
        const form=el('kgImport')
        message.textContent='Đang đọc metadata…'
        const entries=await call(op,{doc:await file(form.elements.doc.files[0])})
        for(const item of entries)for(const k of Object.keys(labels)){
          if(!form.elements[k].value&&item[k])form.elements[k].value=item[k]
        }
        message.textContent='Kiểm tra các trường trước khi nhập.'
        return
      }
      if(op==='personal')return download('browser.json',new Blob([JSON.stringify(snapshot())]))
      if(op==='recover'){
        const data=JSON.parse(await el('kgLocal').files[0].text())
        if(!Object.keys(data).length||Object.keys(data).some(k=>!keys.includes(k)||typeof data[k]!=='string'))throw Error('Sai bản sao')
        for(const k of Object.keys(data)){
          const v=JSON.parse(data[k])
          if(['order','previous'].includes(k)){if(v)await call('',v,'/prepare')}
          else if(!Array.isArray(v))throw Error('Sai danh sách')
        }
        await backup()
        for(const k in data)localStorage[k]=data[k]
        location.reload();return
      }
      if(['test','connect','init','seed'].includes(op))Object.assign(args,Object.fromEntries(new FormData(el('kgConfig'))))
      if(['restore','seed'].includes(op))args.zip=await file(el('kgZip').files[0])
      if(op==='import'){
        const form=new FormData(el('kgImport'))
        args.meta=Object.fromEntries(Object.keys(labels).map(k=>[k,form.get(k)]))
        for(const k of ['doc','order','initial','reference'])args[k]=await file(form.get(k))
        if(!args.doc)throw Error('Chọn bản cuối DOCX')
      }
      if(['ai','advice','draft','contribute'].includes(op)){
        args={id:doc.id,includeDoc:el('kgInclude').checked,base:doc.base,library:doc.library,selected:collect(),items:doc.items}
        if(['ai','advice'].includes(op)){args.task=el('kgTask').value;await call('draft',args)}
      }
      message.textContent='Đang xử lý…'
      const result=await call(op,args)
      if(['test','seed'].includes(op)){message.textContent=result;return}
      if(['export','backup','download','previewDoc'].includes(op)){
        download(op==='previewDoc'?'review.docx':op==='download'?'approved.docx':'library.zip',new Blob([Uint8Array.from(atob(result),c=>c.charCodeAt(0))]))
        message.textContent=['previewDoc','download'].includes(op)?'Đã tải DOCX':'Đã xuất ZIP';return
      }
      if(['open','import','ai','advice','draft','contribute'].includes(op)){
        doc=op==='contribute'?null:result;dirty=false;state=await call('state')
      }else if(op==='inbox')inbox=result
      else {state=result;inbox=null;if(view===5)inbox=await call('inbox')}
      if(tab===7){render();el('kgMessage').textContent='Đã xử lý xong.'}
    }catch(e){message.textContent=e.message;message.scrollIntoView();if(op==='sync')badge('Ngoại tuyến · giữ cache')}
    finally{busy=false}
  }
  async function open(){
    if(tab===7)return
    try{state=await call('state');view=0;render()}catch(e){msg.textContent=e.message}
  }
  return {start,open,render,schedule,filter}
})()
