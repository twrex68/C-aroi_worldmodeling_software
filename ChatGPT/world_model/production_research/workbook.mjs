import {Workbook,SpreadsheetFile} from "@oai/artifact-tool"
import fs from "node:fs"
const data=JSON.parse(fs.readFileSync("sheets.json","utf8").replace(/^\uFEFF/,""))
const wb=Workbook.create(),calc=wb.worksheets.add("Capacity")
const letter=n=>String.fromCharCode(65+n)
function base(s,title,widths,n){
 const end=letter(widths.length-1)
 s.showGridLines=false
 s.mergeCells("A2:"+end+"2")
 s.getRange("A2").values=[[title]]
 const all=s.getRange("A2:"+end+n)
 all.format.font={name:"Arial",size:10,color:"#1D3444"}
 all.format.rowHeight=21
 all.format.verticalAlignment="center"
 widths.forEach((v,i)=>s.getRange(letter(i)+"3").format.columnWidthPx=v)
 const t=s.getRange("A2:"+end+"2")
 t.format.font={name:"Arial",size:14,bold:true,color:"#134B53"}
 t.format.rowHeight=34
 t.format.fill="#E8F1F0"
 s.freezePanes.freezeRows(4)
}
function header(s,q){let a=s.getRange(q);a.format.fill="#1E4B55";a.format.font={name:"Arial",size:10,bold:true,color:"#FFFFFF"};a.format.rowHeight=30;a.format.wrapText=true}
for(const [k,[title,h,width,rows]] of Object.entries(data)){
 const s=wb.worksheets.add(k),e=letter(width.length-1),n=rows.length+4
 base(s,title,width,n)
 s.getRange("A4:"+e+n).values=[h,...rows]
 const table=s.tables.add("A4:"+e+n,true,"Data"+k)
 table.style="TableStyleLight1"
 header(s,"A4:"+e+"4")
 if(k!=="Windows"){
 s.getRange("A5:"+e+n).format.wrapText=true
 rows.forEach((row,i)=>{
 let lines=Math.max(...row.map((v,j)=>String(v??"").split("\n").reduce((a,txt)=>a+Math.max(1,Math.ceil((txt.length+1)*8.3/width[j])),0)))
 if(lines>1)s.getRange("A"+(i+5)).format.rowHeight=Math.min(400,17*lines+10)
 })
 }
 if(k==="Windows")s.getRange("E5:E"+n).setNumberFormat("#,##0.0000")
 if(k==="Classes")s.getRange("C5:G"+n).setNumberFormat("#,##0")
 if(k==="Instances")s.getRange("D5:F"+n).setNumberFormat("#,##0.0")
}
base(calc,"LP dry terrain   /   capacity and schedule sensitivity",[245,150,565],24)
const vals=[
["Quantity","Value","Basis or limitation"],
["Native dry area, km²",null,"Sum of the class groups, rounded by group to 0.001 km²."],
["Nominal cell pitch, m",50,"Fixed specification for this footprint."],
["Nominal cells",null,"Area equivalent before overlap, shoreline corrections and detailed insets."],
["Store allowance, GB",1000,"D-117 decimal GB, not current free space."],
["Reserve for other products, GB",250,"Illustrative. Include existing releases, restart, water and marine data."],
["Bytes per dry cell available",null,"Budget after reserve, not a proposed change of precision."],
["Bytes per dry cell retained",15,"Scenario only. Measure on every family and include restart costs."],
["Dry payload, GB",null,"Before other products. Decimal units."],
["Headroom, GB",null,"A negative number means the retention plan fails."],
["Days for dry build",60,"Illustrative production interval after the methods are qualified."],
["Active hours per day",16,"Elapsed hours with effective workers available."],
["Effective concurrent workers",1,"One until independent scaling and memory are verified."],
["Usable fraction of gross area",0.7,"Illustrative. Count failed work, overlap and rework once."],
["Required accepted km²/hour",null,"All workers combined. Excludes method development."],
["Gross cells/s per worker",null,"Includes losses through the usable fraction above."],
["Measured gross cells/s",null,"Optional input. Leave empty until a representative joined run."],
["Projected active-build days",null,"A missing or zero measured rate gives no forecast."],
["Runway check",null,"An invalid assumption suppresses derived estimates. Check storage separately."],
["Guide","Snapshot","Filter each sheet by its header. Window IDs are read footprints, not authority to write."],
["Evidence","12 Dec 2026","See the report for scope and overrides. The Sources tab lists input hashes for extraction. Flow has per-row sources."]]
calc.getRange("A4:C24").values=vals
calc.getRange("C4:C24").format.wrapText=true
calc.getRange("A4:C24").format.rowHeight=37
header(calc,"A4:C4")
for(const i of [9,11,14,15,16,17,20]){const q=calc.getRange("B"+i);q.format.fill="#E6EFFB";q.format.font={color:"#144BA1",bold:true}}
const ff={5:"SUM(Classes!F5:F21)",7:"B5*1000000/B6^2",10:'IF(AND(B9>=0,ISNUMBER(B9)),(B8-B9)*1000000000/B7,"Check reserve")',12:'IF(B11>0,B7*B11/1000000000,"Check size")',13:'IF(AND(ISNUMBER(B10),ISNUMBER(B12)),B8-B9-B12,"Check inputs")',18:'IF(B22="Valid",B5/(B14*B15),"Check inputs")',19:'IF(B22="Valid",B7/(B14*B15*3600*B16*B17),"Check inputs")',21:'IF(AND(B22="Valid",ISNUMBER(B20),B20>0),B7/(B20*B16*B17*3600*B15),"Unmeasured")',22:'IF(AND(COUNT(B14:B17)=4,B14>0,B15>0,B15<=24,B16>0,B17>0,B17<=1),"Valid","Check inputs")'}
for(const [i,f] of Object.entries(ff))calc.getRange("B"+i).formulas=[["="+f]]
calc.getRange("B5:B21").setNumberFormat("#,##0.00")
calc.getRange("B17").setNumberFormat("0%")
calc.getRange("B7").setNumberFormat("#,##0")
for(const v of [0,30000,null]){
calc.getRange("B20").values=[[v]]
console.log(v,JSON.stringify(calc.getRange("B18:B22").values))}
const rates=wb.worksheets.add("Rates")
base(rates,"Recorded rates   /   historical owner time, not accepted throughput",[195,132,135,132,380],16)
rates.getRange("A4:E4").values=[["Receipt set","Area km²","Owner seconds","km² per hour","Evidence and support"]]
header(rates,"A4:E4")
const jobs=[
["co28 + ct28",11977.4895,["co28","ct28"],"Short strips including seven repaired strips."],
["is28",424.934739,["is28"],"Nine complete 24/74 basins from a selective screen."],
["cj30 + nj30",96824.805157,["cj30","nj30"],"661 extensions of existing coastal fronts."],
["lh37",70676.845368,["lh37"],"43/32 lone mountain, hills and approach."],
["ph37",24443.297095,["ph37"],"Partial release after failed adjoining work."]]
for(const [i,[k,area,keys,note]] of jobs.entries()){
 const n=i+5
 rates.getRange("A"+n+":E"+n).values=[[k,area,null,null,note]]
 const ids=data.Receipts[3].flatMap((v,j)=>keys.includes(v[0])?[j+5]:[])
 if(ids.at(-1)-ids[0]+1!==ids.length)throw Error('receipt sequence')
 rates.getRange("C"+n+":D"+n).formulas=[["=SUM(Receipts!D"+ids[0]+":D"+ids.at(-1)+")","=B"+n+"*3600/C"+n]]
}
rates.getRange("A10:E10").values=[["Both relief cases",null,null,null,"Combined area divided by combined time."]]
rates.getRange("B10:D10").formulas=[["=SUM(B8:B9)","=SUM(C8:C9)","=B10*3600/C10"]]
rates.getRange("A12:E12").values=[["Sensitivity","D09 hours","Other hours","Dry days","Assumes one owner. Hours per day from Capacity."]]
header(rates,"A12:E12")
for(const [i,j] of [8,9,10].entries()){
 const n=i+13
 rates.getRange("A"+n).values=[["D09 + "+["lh37","ph37","pooled relief"][i]]]
 rates.getRange("B"+n+":D"+n).formulas=[["=Classes!F13/D7","=(Capacity!B5-Classes!F13)/D"+j,'=IF(AND(Capacity!B15>0,Capacity!B15<=24),(B'+n+'+C'+n+')/Capacity!B15,"Check hours")']]
 rates.getRange("E"+n).values=[["D09 at extension rate. Other dry terrain at "+["lh37","ph37","combined"][i]+" rate."]]
}
rates.getRange("B5:D15").setNumberFormat("#,##0.00")
rates.getRange("A4:E15").format.rowHeight=38
rates.getRange("E4:E15").format.wrapText=true
console.log(JSON.stringify(rates.getRange("D13:D15").values))

await (await SpreadsheetFile.exportXlsx(wb)).save('Capacity.xlsx')

