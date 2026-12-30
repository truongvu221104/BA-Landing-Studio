"""Exercise the actual browser parser without loading a browser or opening a network."""
import subprocess
from unittest.mock import patch
from urllib.error import HTTPError
from ai import ai_service
with ai_service.request_policy(180,0),patch('urllib.request.urlopen',side_effect=HTTPError('',429,'',{},None)) as send:
    try:
        ai_service.fetch(None,1)
    except HTTPError:
        pass
    assert send.call_count==1
subprocess.run(['node','-e',r"""
require('./frontend/modules/ai-core.js')
const assert=require('node:assert/strict')
const {validURL,defaults,validate,templates}=AICore
assert(!defaults.api && defaults.strict && defaults.confirm && !defaults.retries)
assert(validURL('https://chatgpt.com/g/g-demo/c/qa'))
for(const url of ['javascript:alert(1)','http://chatgpt.com/c/x','https://chatgpt.com.evil/c/x',
 'https://chatgpt.com/c/x?key=a','https://user@chatgpt.com/c/x','https://chatgpt.com/share/a'])
 assert(!validURL(url))
const ids={schemaVersion:'1.0',projectId:'p',orderVersion:'v',step:'ORDER',requestId:'req'}
const req={ids,tab:0},data={sources:{S1:{sheet:'Sheet1',row:'2',text:'login'}}}
const item={title:'A',detail:'B',quote:'login',source:'S1',classification:'Gốc',confidence:'Cao'}
const obj={...ids,status:'success',data:{items:[item]},warnings:[],references:['S1'],unresolvedQuestions:[]}
const check=o=>validate(JSON.stringify(o),req,data)
check(obj)
assert.throws(()=>validate('bad',req,data))
for(const key in ids)assert.throws(()=>check({...obj,[key]:'wrong'}))
for(const patch of [{warnings:1},{status:'error'},{references:[]},{references:['S1','S2']},
 {data:{items:[item,item]}},{data:null},{unexpected:true}])assert.throws(()=>check({...obj,...patch}))
for(const patch of [{quote:'invented'},{title:null},{source:'S2'},{confidence:'unknown'},{detail:''}])
 assert.throws(()=>check({...obj,data:{items:[{...item,...patch}]}}))
const story=Object.fromEntries(templates[5].fields.map(k=>[k,'A']))
story.source='S1'
const storyIds={...ids,step:'STORY'}
assert.throws(()=>validate(JSON.stringify({...obj,...storyIds,data:{items:[story]}}),
 {ids:storyIds,tab:5},{sources:{S1:{status:'CONFIRMED',rules:'B'}}}),/Business Rules/)
console.log('PASS URL, envelope, sources, enums, duplicate, confirmed rules')
"""],check=True)
