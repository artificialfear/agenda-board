const fs=require('fs'),a=require('assert');
// --- fake Slides table
function cellObj(txt){let t=txt+'\n';let style={font:'Lato',size:20,bold:true,color:'#1F2A44'},align='CENTER';
 const tr={asString:()=>t,setText(x){t=x+'\n';style={font:'Arial',size:14,bold:false,color:'#000000'};align='START';return tr;},
  getTextStyle:()=>({getFontFamily:()=>style.font,getFontSize:()=>style.size,isBold:()=>style.bold,
   getForegroundColor:()=>({asRgbColor:()=>({asHexString:()=>style.color})}),
   setFontFamily:v=>style.font=v,setFontSize:v=>style.size=v,setBold:v=>style.bold=v,setForegroundColor:v=>style.color=v}),
  getParagraphStyle:()=>({getParagraphAlignment:()=>align,setParagraphAlignment:v=>align=v}),_s:()=>style,_a:()=>align};
 return {getText:()=>tr};}
function mkTable(){const g=[['CLOSING','MON','WED','THURS','FRI'],['Effort',' ',' ',' ',' '],['Performance',' ',' ',' ',' '],['Attitude',' ',' ',' ',' ']].map(r=>r.map(cellObj));
 return {getNumRows:()=>4,getNumColumns:()=>5,getCell:(r,c)=>g[r][c],g};}
const tables={};
const PET={SHAPE:'S',TABLE:'T'};
const slides=['1st','3rd','4th','6th','7th'].map(b=>{const tb=mkTable();tables[b]=tb;
 return {getPageElements:()=>[{getPageElementType:()=>'S',asShape:()=>({getText:()=>({asString:()=>b+' Block Agenda\n'})})},{getPageElementType:()=>'T',asTable:()=>tb}]};});
global.SlidesApp={PageElementType:PET,openById:()=>({getSlides:()=>slides})};
// --- fake sheet
let rows=[];
const sh={getLastRow:()=>rows.length,getRange:(r,c,nr,nc)=>({setValues(v){v.forEach((line,i)=>{rows[r-1+i]=line.slice();});return this;},setFontWeight(){return this;},
  getDisplayValues:()=>rows.slice(r-1,r-1+nr).map(x=>x.slice(0,nc).map(String))}),deleteRow:i=>rows.splice(i-1,1),setFrozenRows(){}};
global.SpreadsheetApp={openById:()=>({getSheetByName:()=>rows.length?sh:null,insertSheet:()=>sh})};
const props={};global.PropertiesService={getScriptProperties:()=>({getProperty:k=>props[k]||null,setProperty:(k,v)=>props[k]=v})};
global.LockService={getScriptLock:()=>({waitLock(){},releaseLock(){}})};
global.ContentService={MimeType:{JSON:'j'},createTextOutput:s=>({setMimeType:()=>JSON.parse(s)})};
global.Session={getScriptTimeZone:()=>'America/New_York'};
global.Utilities={formatDate:()=>'2026-11-09',getUuid:()=>'abcd-efgh-ijkl-mnop-qrst-uvwx'};
global.Logger={log(){}};
let trig=[];global.ScriptApp={getProjectTriggers:()=>trig,deleteTrigger(){},WeekDay:{MONDAY:'MON'},getService:()=>({getUrl:()=>'https://script.google.com/macros/s/X/exec'}),
 newTrigger:f=>({timeBased:()=>({onWeekDay:()=>({atHour:()=>({create(){trig.push(f);}})})})})};
eval(fs.readFileSync(require('path').join(__dirname,'..','apps-script','ClosingScores.gs'),'utf8'));
setupClosingScores(); const K=props.closingKey; a.ok(K&&K.length===20); a.deepEqual(trig,['clearClosingScores']);
a.equal(doGet({parameter:{a:'get',block:'1st',k:'nope'}}).ok,false);
let r=doGet({parameter:{a:'get',block:'1st',k:K}}); a.deepEqual(r.days,['MON','WED','THURS','FRI']); a.deepEqual(r.rows,['Effort','Performance','Attitude']); a.equal(r.values[0][0],'');
r=doGet({parameter:{a:'set',block:'3rd',k:K,row:'Effort',day:'MON',v:'3'}}); a.ok(r.ok,r.error); a.equal(r.values[0][0],'3');
const c=tables['3rd'].g[1][1].getText(); a.equal(c._s().font,'Lato'); a.equal(c._s().size,20); a.equal(c._a(),'CENTER');
a.equal(rows.length,2); a.deepEqual(rows[1].slice(0,5),['2026-11-09','3rd','MON','Effort',3]);
doGet({parameter:{a:'set',block:'3rd',k:K,row:'Effort',day:'MON',v:'2'}}); a.equal(rows.length,2); a.equal(rows[1][4],2);   // correction replaces
doGet({parameter:{a:'set',block:'3rd',k:K,row:'attitude',day:'mon',v:'1'}}); a.equal(rows.length,3);
a.equal(doGet({parameter:{a:'set',block:'3rd',k:K,row:'Effort',day:'MON',v:'5'}}).ok,false);
a.equal(doGet({parameter:{a:'set',block:'3rd',k:K,row:'Effort',day:'TUES',v:'2'}}).error.includes('No "TUES" column'),true);
a.equal(doGet({parameter:{a:'set',block:'2nd',k:K,row:'Effort',day:'MON',v:'2'}}).ok,false);
doGet({parameter:{a:'set',block:'3rd',k:K,row:'Attitude',day:'MON',v:''}}); a.equal(rows.length,2);   // cleared box removes log row
clearClosingScores(); a.equal(doGet({parameter:{a:'get',block:'3rd',k:K}}).values[0][0],''); a.equal(tables['3rd'].g[1][0].getText().asString(),'Effort\n');
// v1.1 config: no Board Settings tab -> empty; with rows -> name/value pairs (blank values dropped); key still required
global.SpreadsheetApp={openById:()=>({getSheetByName:n=>n==='Board Settings'?null:sh,insertSheet:()=>sh})};
a.deepEqual(doGet({parameter:{a:'config',k:K}}).config,{});
const bsRows=[['Setting','Value'],['Method book PDF link','https://drive.google.com/file/d/abc/view'],['Unused','']];
const bs={getLastRow:()=>bsRows.length,getRange:(r,c,nr,nc)=>({getDisplayValues:()=>bsRows.slice(r-1,r-1+nr).map(x=>x.slice(c-1,c-1+nc))})};
global.SpreadsheetApp={openById:()=>({getSheetByName:n=>n==='Board Settings'?bs:sh,insertSheet:()=>sh})};
a.deepEqual(doGet({parameter:{a:'config',k:K}}).config,{'Method book PDF link':'https://drive.google.com/file/d/abc/view'});
a.equal(doGet({parameter:{a:'config',k:'x'}}).ok,false);
// v1.10 voices: the private Drive file as-is; have = same version → {same:true}; key required; a missing file → ok:false
let vReads=0;global.DriveApp={getFileById:id=>{a.equal(id,CLOSING.VOICES_ID);return {getLastUpdated:()=>new Date(1700000000000),
 getBlob:()=>({getDataAsString:()=>{vReads++;return '{"v":1,"clips":{"test a":"QUJD"}}';}})};}};
r=doGet({parameter:{a:'voices',k:K}}); a.ok(r.ok); a.equal(r.ver,'1700000000000'); a.deepEqual(r.voices.clips,{'test a':'QUJD'}); a.equal(vReads,1);
r=doGet({parameter:{a:'voices',k:K,have:'1700000000000'}}); a.ok(r.ok&&r.same); a.equal(r.voices,undefined); a.equal(vReads,1);
a.equal(doGet({parameter:{a:'voices',k:'nope'}}).ok,false); a.equal(vReads,1);
global.DriveApp={getFileById:()=>{throw new Error('File not found');}};
r=doGet({parameter:{a:'voices',k:K}}); a.equal(r.ok,false); a.ok(/not found/.test(r.error));
// v1.16 seats: newest "flipped" PDF for the class's grade; have = same → {same}; none → {none}; setting folder / off; key required
let seatFiles=[],seatFolder=null,seatReads=0;
const mkF=(id,name,t,mime)=>({getId:()=>id,getName:()=>name,getMimeType:()=>mime||'application/pdf',getLastUpdated:()=>new Date(t),
 getBlob:()=>({getBytes:()=>{seatReads++;return [65,66,67];}})});
global.Utilities.base64Encode=b=>Buffer.from(b).toString('base64');
global.DriveApp={getFolderById:id=>{seatFolder=id;let i=0;return {getFiles:()=>({hasNext:()=>i<seatFiles.length,next:()=>seatFiles[i++]})};}};
seatFiles=[mkF('A','6th Grade Band.pdf',5),mkF('B','6th grade band (flipped).pdf',3),mkF('C','7th grade (flipped).pdf',4),mkF('D','8th grade (flipped).pdf',2),
 mkF('E','7th grade (flipped) old.pdf',1),mkF('F','17th grade flipped.pdf',9),mkF('G','7th grade flipped notes.docx',9,'application/vnd.google-apps.document')];
r=doGet({parameter:{a:'seats',block:'3rd',k:K}}); a.ok(r.ok,r.error); a.equal(r.name,'7th grade (flipped)'); a.equal(r.ver,'C:4'); a.equal(r.pdf,'QUJD');
a.equal(seatFolder,CLOSING.SEATS_FOLDER);
r=doGet({parameter:{a:'seats',block:'4th',k:K,have:'C:4'}}); a.ok(r.same); a.equal(r.pdf,undefined); a.equal(seatReads,1);
a.equal(doGet({parameter:{a:'seats',block:'6th',k:K}}).ver,'B:3'); a.equal(doGet({parameter:{a:'seats',block:'7th',k:K}}).ver,'B:3');
a.equal(doGet({parameter:{a:'seats',block:'1st',k:K}}).ver,'D:2');
seatFiles=[mkF('A','6th Grade Band.pdf',5)]; r=doGet({parameter:{a:'seats',block:'6th',k:K}}); a.ok(r.ok&&r.none);
a.equal(doGet({parameter:{a:'seats',block:'1st',k:'nope'}}).ok,false); a.equal(doGet({parameter:{a:'seats',block:'2nd',k:K}}).ok,false);
bsRows.push(['Seating charts folder','https://drive.google.com/drive/folders/1ZZZZZZZZZZZZZZZZZZZZZZZZZ?usp=x']);
seatFiles=[mkF('D','8th grade (flipped).pdf',2)]; a.equal(doGet({parameter:{a:'seats',block:'1st',k:K}}).ver,'D:2'); a.equal(seatFolder,'1ZZZZZZZZZZZZZZZZZZZZZZZZZ');
bsRows[bsRows.length-1][1]='off'; seatFolder=null; r=doGet({parameter:{a:'seats',block:'1st',k:K}}); a.ok(r.none); a.equal(seatFolder,null);
console.log('ClosingScores.gs checks ok');
