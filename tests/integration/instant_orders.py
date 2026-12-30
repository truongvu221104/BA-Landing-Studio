"""Verify prompt size and Excel provenance against local QA fixtures."""
import json
import os
import subprocess
from pathlib import Path
from backend.engine import analyze

script = r"""
require('./frontend/modules/ai-core.js')
const assert=require('node:assert/strict')
const order=JSON.parse(require('fs').readFileSync(0,'utf8'))
const data=AICore.input(order,0)
const row=Object.values(data.sources).find(s=>s.sheet&&s.row&&s.text)
assert(row && data.file===order.file)
assert(order.sheets.find(s=>s.name===row.sheet).rows[row.row][0].cell===row.text.split(' ')[0])
const ids={schemaVersion:'1.0',requestId:'x'.repeat(36),projectId:order.projectId,orderVersion:'x'.repeat(64),step:'ORDER'}
const text=AICore.prompt({tab:0,ids},data)
console.log('chars',text.length)
assert(text.length<180000)
"""
for code in ['T031','T037','T028']:
    path=next(Path(os.environ['BA_DATA']).glob('*'+code+'*.xlsx'),None)
    if not path:
        raise FileNotFoundError(code)
    order=analyze(path.read_bytes(),path.name)
    print(code,len(order['sheets']),len(order['features']),flush=True)
    subprocess.run(['node','-e',script],input=json.dumps(order).encode(),check=True)
