const vm=require('vm'),fs=require('fs'),assert=require('assert')
const read=f=>fs.readFileSync(f,'utf8')
const c={structuredClone,alert(){},confirm:()=>true,localStorage:{},page:{},msg:{},document:{getElementById:()=>({scrollIntoView(){}})}}
vm.createContext(c)
const run=s=>vm.runInContext(s,c)
run(read('frontend/dynamic-form.js'))
for(const file of ['modules/excel-viewer.js', 'modules/order.js', 'modules/comparison.js', 'js/app.js'])run(fs.readFileSync('frontend/'+file,'utf8').split("fetch('/logic')")[0])
let failed=0
for(const [a,b,source,target] of JSON.parse(read('pairs.json'))){
 try{
  const original=JSON.stringify(source)
  c.source=source;c.target=target
  const before=JSON.stringify(target.fields)
  run("d={features:[source]};lib=[];publish(0);d={features:[target],issues:[],meta:{Tên:{value:'QA'}},file:'QA'};reuse(0,0)")
  assert.equal(original,JSON.stringify(source))
  assert.equal(before,JSON.stringify(target.fields))
  assert(target.reference.includes('BA ·'))
  assert(!/Game QA cũ|Quà cũ|Nhân vật cũ|example.test|01\/01\/2025|Server QA cũ/.test(JSON.stringify(target)))
  assert(run("matchesFor(target).some(m=>m.source===target.reference)"))
  run("reuse(0,0,{ids:reusable(target,lib[0]).map(([q])=>q.id),text:{ac:'Given QA When BA Then OK'}})")
  assert.equal(target.ac,'Given QA When BA Then OK')
  assert.equal(original,JSON.stringify(source))
  assert(!/Game QA cũ|Quà cũ|Nhân vật cũ|example.test|01\/01\/2025|Server QA cũ/.test(JSON.stringify(target)))
  console.log('PASS',a,b)
 }catch(e){console.error('FAIL',a,b,e.message);failed++}
}
assert.equal(failed,0)
run("d.features[0].fields[0].state='vh';selected=0")
c.confirm=()=>false
const previous=run('JSON.stringify(d)')
run("choose(0,'Khác')")
assert.equal(previous,run('JSON.stringify(d)'))
console.log('PASS protected VH')
