// REUSE CHECK: reads the review manifest; uses the bundled artifact-tool writer, no producer changes.
import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
const dir=path.resolve('Review/overlays and ai output/LP_target_manifest_20261019');
const data=JSON.parse(await fs.readFile(path.join(dir,'LP_feature_manifest.json'),'utf8'));
const wb=Workbook.create();
const names=['Ranges','Mountain facets','Author passes','Derived corridors','Lone components','Rough regions','Plains','Riftlands','Fjord trunks','Fjord branches','Carrand lakes','Carrand links','Falls','Basins','Seas','Coasts','Islands'];
const intro=wb.worksheets.add('READ ME'); intro.showGridLines=false; intro.tabColor='#17324D';
const notes=[
  ['LP feature target manifest','2026-10-19'],
  ['Purpose','Source-bound review inventory before any full-sheet terrain run'],
  ['Status','Neither terrain acceptance nor final GIS delivery'],
  ['Coordinates','LP native y/x; lat/lon are approximate registered source locations'],
  ['Plate ID','Find this ID in the companion LP_feature_locator_plates.pdf'],
  ['IDs','Author passes and derived corridors are separate; lone component IDs are generation scoped'],
  ['Fjords','Current R145c control: 118,580 total; earlier 146,885 count is superseded'],
  ['Carrand','Approved beds/geography remain definitive carry; surrounding fit and numerical drops pending'],
  ['Sea polygons','Accepted source-map boundaries; final GIS polygons wait for final shoreline'],
  ['Legend','Control approved/ruled ≠ physically qualified terrain; see standing in each tab'],
  ['Next gate','Review features and correct or approve target list, then qualify held runner for full sheet'],
];
intro.getRangeByIndexes(0,0,notes.length,2).values=notes;
intro.getRange('A1:B1').format.fill='#17324D'; intro.getRange('A1:B1').format.font={bold:true,color:'#FFFFFF',size:14};
intro.getRange('A:A').format.columnWidth=27; intro.getRange('B:B').format.columnWidth=88;
intro.getRange('A15:C15').values=[['Feature set','Rows','Plate family']];
intro.getRange('A15:C15').format.fill='#2A5A75'; intro.getRange('A15:C15').format.font={bold:true,color:'#FFFFFF'};
intro.getRangeByIndexes(15,0,names.length,3).values=names.map(n=>[n,data.counts[n],({Ranges:'RG','Mountain facets':'MF', 'Author passes':'PA','Derived corridors':'CO','Lone components':'LN','Rough regions':'RR',Plains:'PL',Riftlands:'RF','Fjord trunks':'FJ','Fjord branches':'FJ','Carrand lakes':'CA','Carrand links':'CA',Falls:'CA',Basins:'BA',Seas:'SE',Coasts:'SE',Islands:'IS'})[n]]);
for(const [idx,name] of names.entries()){
  const sheet=wb.worksheets.add(name); sheet.showGridLines=false;
  sheet.tabColor=idx<4?'#41758A':idx<9?'#7D6541':idx<13?'#346B62':'#697398';
  const rows=data.tabs[name]; const keys=[...new Set((name==='Fjord branches'?rows.slice(0,1):rows).flatMap(r=>Object.keys(r)))];
  const matrix=name==='Fjord branches'?[]:rows.map(r=>keys.map(k=>{const v=r[k];return v==null?'':typeof v==='object'?JSON.stringify(v):v;}));
  sheet.getRangeByIndexes(0,0,1,keys.length).values=[keys];
  sheet.getRangeByIndexes(0,0,1,keys.length).format.fill='#17324D';
  sheet.getRangeByIndexes(0,0,1,keys.length).format.font={bold:true,color:'#FFFFFF'};
  sheet.getRangeByIndexes(0,0,1,keys.length).format.rowHeight=28;
  for(let start=0;start<matrix.length;start+=2000){
    const block=matrix.slice(start,start+2000);
    sheet.getRangeByIndexes(start+1,0,block.length,keys.length).values=block;
  }
  sheet.freezePanes.freezeRows(1);
  for(let j=0;j<keys.length;j++){
    const k=keys[j]; const width=k==='standing'?55:k==='hull_xy'?25:k==='bbox_yxyx'?23:k==='provinces'?30:k==='name'?25:k==='kind'||k==='family'?29: k==='id'?26:18;
    sheet.getRangeByIndexes(0,j,Math.min(rows.length+1,100),1).format.columnWidth=width;
  }
  console.log(name,rows.length,keys.length);
}
wb.recalculate();
const chk=await wb.inspect({kind:'region',sheetId:'READ ME',range:'A1:C20',maxChars:3000});
console.log(String(chk.ndjson??chk).slice(0,3000));
const file=await SpreadsheetFile.exportXlsx(wb);
await file.save(path.join(dir,'LP_feature_target_manifest_base.xlsx'));
console.log('saved');
