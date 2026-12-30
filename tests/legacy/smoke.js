const fs=require('fs'), vm=require('vm'), assert=require('assert')
let c={localStorage:{},page:{},document:{getElementById:()=>({scrollIntoView(){}})},msg:{},alert(){},confirm:()=>true}
vm.createContext(c)
function run(code){return vm.runInContext(code,c)}
for(const file of ['modules/excel-viewer.js', 'modules/order.js', 'modules/comparison.js', 'js/app.js'])run(fs.readFileSync('frontend/'+file,'utf8').split("fetch('/logic')")[0])
run(fs.readFileSync('frontend/dynamic-form.js','utf8'))
c.data=JSON.parse(fs.readFileSync('data/samples/T031.json'))
c.logic=JSON.parse(fs.readFileSync('data/logic.json'))
run('d=data;lib=logic')
for(let i=0;i<6;i++){run('tab='+i+';render()');assert(c.page.innerHTML.length>500)}
run('reuse(0,3);d=JSON.parse(localStorage.order)')
assert(run("d.features[0].status=='INHERITED'"))
run("d.features[0].status='CONFIRMED';publish(0)")
assert(JSON.parse(c.localStorage.custom).length===1)
console.log('PASS Node simulated DOM: 6 tabs, reuse, persistence, library save')
