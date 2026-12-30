import { Workbook, SpreadsheetFile } from "@oai/artifact-tool"
import fs from "node:fs/promises"
const tables=JSON.parse(await fs.readFile("artifacts/v0.3.2/test-results/tables.json","utf8"))
for(const [name,head,rows,widths] of tables){
 const book=Workbook.create(),s=book.worksheets.add("QA")
 const cells=s.getRangeByIndexes(0,0,rows.length+1,head.length)
 cells.values=[head,...rows]
 cells.format.wrapText=true
 cells.format.verticalAlignment="center"
 cells.format.rowHeight=91
 cells.format.font={name:"Calibri",size:11,color:"#16304B"}
 widths.forEach((w,i)=>s.getRangeByIndexes(0,i,1,1).format.columnWidth=w)
 const h=s.getRangeByIndexes(0,0,1,head.length)
 h.format.fill="#123954";h.format.font={bold:true,color:"#FFFFFF",size:11};h.format.rowHeight=35
 rows.forEach((row,i)=>{
  const r=s.getRangeByIndexes(i+1,0,1,head.length)
  if(i%2===0)r.format.fill="#EDF4F8"
  const status=row.findIndex(x=>['FAIL','BLOCKED','SKIPPED','PASS'].includes(x))
  if(status>=0)s.getRangeByIndexes(i+1,status,1,1).format.fill={PASS:"#DDF4EB",SKIPPED:"#EEEFF6",BLOCKED:"#FFE7B8",FAIL:"#FFD5D5"}[row[status]]
 })
 s.freezePanes.freezeRows(1)
 book.recalculate()
 console.log((await book.inspect({kind:"table",range:"QA!A1:C2",include:"values",tableMaxRows:2,tableMaxCols:3})).ndjson.slice(0,180))
 const preview=await book.render({sheetName:"QA",range:"A1:"+String.fromCharCode(64+head.length)+"4",scale:0.8})
 await fs.writeFile("artifacts/v0.3.2/screenshots/"+name+".png",new Uint8Array(await preview.arrayBuffer()))
 await (await SpreadsheetFile.exportXlsx(book)).save("docs/QA/v0.3.2/"+name+".xlsx")
}
