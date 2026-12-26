from pathlib import Path
import hashlib

ROOT = Path(".")
TARGETS = [ROOT/"patches.js", ROOT/"WEB_VERSION/patches.js", ROOT/"app/src/main/assets/www/patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX541: patches.js runtime mirrors missing")

PATCH = r"""
/* FIX541: bind the active driver report buttons to the actual selected driver's daily records. */
(function fix541ActiveDriverDailyReport(){
 if(window.__FIX541_ACTIVE_DRIVER_DAILY_REPORT__)return;
 window.__FIX541_ACTIVE_DRIVER_DAILY_REPORT__=true;
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]).replace(/[٠-٩]/g,d=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/\s+/g,' ').trim();
 const esc=v=>String(v??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const number=v=>{const n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const money=v=>fa(Math.round(number(v)).toLocaleString('en-US'));
 const dateParts=v=>{const m=en(v).replace(/[\/\-.]/g,'٫').match(/(1[34]\d{2})٫(\d{1,2})٫(\d{1,2})/);return m?{y:+m[1],m:+m[2],d:+m[3],key:m[1]+String(m[2]).padStart(2,'0')+String(m[3]).padStart(2,'0')}:null};
 const dateText=v=>{const p=dateParts(v);return p?fa(p.y+'٫'+String(p.m).padStart(2,'0')+'٫'+String(p.d).padStart(2,'0')):fa(String(v??'').replace(/[\/\-.]/g,'٫'))};
 const isLeave=r=>{const status=clean(r?.['وضعیت کارکرد']||r?.['وضعیت روز']||'');if(status==='مرخصی'||!!clean(r?.['روز مرخصی']||''))return true;const v=clean(r?.['مرخصی']||'');return /^(مرخصی|تعطیل)(?:\\s*[-–—:]\\s*.*)?$/i.test(v)||/^(شنبه|یکشنبه|دوشنبه|سه‌شنبه|چهارشنبه|پنجشنبه|جمعه)$/i.test(v)};
 const readRows=()=>{try{return typeof load==='function'?(load('records:کارکرد راننده‌ها')||[]):JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]')}catch(e){return []}};
 const driverName=r=>clean(r['نام راننده']||r['نام و نام خانوادگی راننده']||r['نام کامل راننده']||[r['نام'],r['نام خانوادگی']].filter(Boolean).join(' '));
 const recDate=r=>r['تاریخ']||r._date||'';
 const timeMinutes=v=>{const m=en(v).match(/(\d{1,3})\s*[:٫]\s*(\d{1,2})/);return m?+m[1]*60+ +m[2]:number(v)};
 const netMinutes=r=>{
  if(isLeave(r))return 0;
  if(typeof window.driverWorkMinutes==='function'){const n=number(window.driverWorkMinutes(r));if(n>0)return n;}
  const stored=number(r['کارکرد خالص (دقیقه)']||r['کارکرد خالص دقیقه']||r['مدت کارکرد (دقیقه)']);
  if(stored>0)return stored;
  const start=timeMinutes(r['شروع']||r['ساعت شروع کار']||r['ساعت شروع']);
  const end=timeMinutes(r['پایان']||r['ساعت پایان کار']||r['ساعت پایان']);
  if(end>start)return Math.max(0,end-start-timeMinutes(r['صبحانه']||r['تایم صبحانه'])-timeMinutes(r['ناهار']||r['تایم ناهار'])-timeMinutes(r['تعمیر']||r['تعمیرات'])-timeMinutes(r['جریمه']));
  return 0;
 };
 const recordAmount=r=>isLeave(r)?0:(typeof window.driverWorkAmount==='function'?number(window.driverWorkAmount(r)):number(r['مبلغ کارکرد برآوردی']||r['مبلغ کارکرد']||r['جمع مبلغ کارکرد']||r['مبلغ کل']));
 const duration=m=>fa(Math.floor(m/60))+' ساعت و '+fa(Math.round(m%60))+' دقیقه';
 const selectedRows=()=>{
  const fromEl=document.getElementById('dwReportFrom'),toEl=document.getElementById('dwReportTo'),driverEl=document.getElementById('dwReportDriver');
  const from=dateParts(fromEl?.value||''),to=dateParts(toEl?.value||''),selected=clean(driverEl?.value||'');
  return readRows().filter(r=>{
   const name=driverName(r),d=dateParts(recDate(r));
   if(selected&&name!==selected)return false;
   if(from&&(!d||d.key<from.key))return false;
   if(to&&(!d||d.key>to.key))return false;
   return !!name;
  }).sort((a,b)=>(dateParts(recDate(a))?.key||'').localeCompare(dateParts(recDate(b))?.key||''));
 };
 const calc=rows=>({minutes:rows.reduce((s,r)=>s+netMinutes(r),0),amount:rows.reduce((s,r)=>s+recordAmount(r),0)});
 function showSummary(rows,name,from,to){
  const host=document.getElementById('dwReportRows');if(!host)return;
  host.querySelectorAll('.fix541DriverFolder').forEach(x=>x.remove());
  if(!name)return;
  const t=calc(rows),card=document.createElement('section');card.className='fix541DriverFolder';
  card.innerHTML='<div class="fix541FolderHead"><span>📁</span><b>پوشه سوابق راننده: '+esc(name)+'</b></div>'+
   '<div class="fix541Grid"><div><small>تعداد ثبت‌ها</small><strong>'+fa(rows.length)+'</strong></div>'+
   '<div><small>مجموع ساعات کاری</small><strong>'+duration(t.minutes)+'</strong></div>'+
   '<div><small>جمع مبلغ کارکرد ساعتی</small><strong>'+money(t.amount)+' تومان</strong></div>'+
   '<div><small>بازه تاریخی</small><strong>'+dateText(from)+' تا '+dateText(to)+'</strong></div></div>';
  host.appendChild(card);
 }
 // FIX542: keep Jalali search dates in fixed YYYY٫MM٫DD order after calendar initialization.
 const normalizeSearchDate=el=>{
  if(!el)return;
  const raw=String(el.value||'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
  const m=raw.match(/(1[34]\d{2})[٫./-](\d{1,2})[٫./-](\d{1,2})/);
  if(m)el.value=fa(m[1]+'٫'+String(m[2]).padStart(2,'0')+'٫'+String(m[3]).padStart(2,'0'));
  el.setAttribute('dir','ltr');el.style.direction='ltr';el.style.textAlign='center';el.style.unicodeBidi='isolate';el.style.fontVariantNumeric='tabular-nums';
 };
 document.addEventListener('blur',e=>{if(e.target?.id==='dwReportFrom'||e.target?.id==='dwReportTo')normalizeSearchDate(e.target);},true);
 document.addEventListener('change',e=>{if(e.target?.id==='dwReportFrom'||e.target?.id==='dwReportTo'){normalizeSearchDate(e.target);window.buildDriverReport?.();}},true);
 const style=document.createElement('style');
 style.textContent='.fix541DriverFolder{display:block;clear:both;width:100%;box-sizing:border-box;margin:18px 0 30px;padding:14px;border:1px solid #b8c8bd;border-radius:13px;background:#fff}.fix541FolderHead{display:flex;align-items:center;gap:9px;margin-bottom:12px;font-size:15px}.fix541FolderHead span{font-size:23px}.fix541Grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.fix541Grid>div{min-width:0;padding:10px;border:1px solid #e0e6e2;border-radius:8px}.fix541Grid small{display:block;color:#526258}.fix541Grid strong{display:block;margin-top:5px;font-size:14px;line-height:1.8;overflow-wrap:anywhere}';
 document.head.appendChild(style);

 window.buildDriverReport=function(){
  const rows=selectedRows(),driverEl=document.getElementById('dwReportDriver'),from=document.getElementById('dwReportFrom')?.value||'',to=document.getElementById('dwReportTo')?.value||'',name=clean(driverEl?.value||'');
  const t=calc(rows);
  window._driverPeriodStatement={reports:name?[{name,works:rows,minutes:t.minutes,total:t.amount}]:[],from,to,selected:name,rows};
  window._reportData=window._driverPeriodStatement.reports;window._filteredReport=window._reportData;
  const host=document.getElementById('dwReportRows');
  if(host){
   host.innerHTML=rows.length?'<div class="fix541ResultNote">تعداد '+fa(rows.length)+' ثبت کارکرد برای '+esc(name||'رانندگان')+' پیدا شد.</div>':'<div class="fix541ResultNote">برای راننده و بازهٔ انتخاب‌شده سابقه‌ای پیدا نشد.</div>';
   showSummary(rows,name,from,to);
  }
  return window._driverPeriodStatement;
 };
 function printSelected(){
  const st=window._driverPeriodStatement;
  const name=clean(document.getElementById('dwReportDriver')?.value||st?.selected||'');
  if(!name){window.appToast?.('ابتدا یک راننده را انتخاب کنید.');return true;}
  if(!st||st.selected!==name)window.buildDriverReport();
  const statement=window._driverPeriodStatement,rows=statement?.rows||[];
  const from=statement?.from||'',to=statement?.to||'',totals=calc(rows);
  const body=rows.map(r=>{
   const date=dateText(recDate(r));
   const start=r['شروع']||r['ساعت شروع کار']||r['ساعت شروع']||'—';
   const breakfast=r['صبحانه']||r['تایم صبحانه']||'—';
   const repair=r['تعمیر']||r['تعمیرات']||'—';
   const fine=r['جریمه']||'—';
   const lunch=r['ناهار']||r['تایم ناهار']||'—';
   const end=r['پایان']||r['ساعت پایان کار']||r['ساعت پایان']||'—';
   const mins=netMinutes(r),daily=isLeave(r)?'مرخصی':(r['کارکرد خالص']||duration(mins));
   return '<tr><td>'+esc(date)+'</td><td>'+esc(fa(start))+'</td><td>'+esc(fa(breakfast))+'</td><td>'+esc(fa(repair))+'</td><td>'+esc(fa(fine))+'</td><td>'+esc(fa(lunch))+'</td><td>'+esc(fa(end))+'</td><td>'+esc(fa(daily))+'</td></tr>';
  }).join('');
  const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش کارکرد راننده</title><style>'+
   '@page{size:A4 landscape;margin:5mm}*{box-sizing:border-box}html,body{margin:0;padding:0}body{font-family:Tahoma,Arial,sans-serif;direction:rtl;color:#17231e;font-size:9pt;line-height:1.5}header{text-align:center;background:#12372d!important;color:#fff!important;border-bottom:2px solid #0b241d;padding:3mm 0 4mm;margin-bottom:3mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}header h1{font-size:15pt;margin:0 0 1mm}header div{font-size:10pt}h2{text-align:center;font-size:12pt;margin:2mm 0}.period{text-align:center;font-weight:bold;margin:2mm 0 3mm}.summary{display:flex;gap:3mm;margin:2mm 0 4mm}.summary div{border:1px solid #9aa79f;border-radius:2mm;padding:2mm;flex:1;text-align:center}.summary b{display:block;margin-bottom:1mm}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{border:1px solid #718078;padding:2mm 1mm;text-align:center;overflow-wrap:anywhere;font-size:8pt}thead th{background:#e8eee9;font-weight:bold}tbody tr:nth-child(even){background:#f7f9f7}.total{margin-top:3mm;font-weight:bold;text-align:left}.signs{display:flex;gap:10mm;margin-top:9mm;page-break-inside:avoid}.signs div{flex:1;text-align:center;border-top:1px solid #333;padding-top:2mm}@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}'+
   '</style></head><body><header><h1>شرکت صنعتی و معدنی گوهر زمین ایران</h1><div>سامانه مدیریت هوشمند معادن</div></header>'+
   '<h2>گزارش کارکرد راننده '+esc(name)+' بازه تاریخ '+esc(dateText(from))+' تا '+esc(dateText(to))+'</h2>'+
   
   '<div class="summary"><div><b>تعداد ثبت‌ها</b>'+fa(rows.length)+'</div><div><b>مجموع ساعات کاری</b>'+duration(totals.minutes)+'</div><div><b>جمع مبلغ کارکرد ساعتی</b>'+money(totals.amount)+' تومان</div></div>'+
   '<table><thead><tr><th>تاریخ</th><th>ساعت شروع کار</th><th>تایم صبحانه</th><th>تعمیرات</th><th>جریمه</th><th>تایم ناهار</th><th>ساعت پایان کار</th><th>جمع آن روز</th></tr></thead><tbody>'+
   (body||'<tr><td colspan="8">در بازهٔ انتخاب‌شده سابقه‌ای ثبت نشده است.</td></tr>')+'</tbody></table>'+
   '<div class="total">جمع مبلغ کارکرد: '+money(totals.amount)+' تومان</div><div class="signs"><div>امضاء راننده</div><div>امضاء کارفرمایان</div></div></body></html>';
  if(window.MinePrint?.printHtml){window.MinePrint.printHtml(html);return true;}
  const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد؛ مجوز پنجره بازشو را بررسی کنید.');return true;}
  w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print();},450);return true;
 }
 window.driverWorkReportPrint=printSelected;
 window.printDriverPeriodStatement=printSelected;
 window.reportPrint=function(){return printSelected()};
 document.addEventListener('change',e=>{
  if(e.target?.id==='dwReportDriver'){const a=document.getElementById('dwReportRows');if(a)a.innerHTML='';window._driverPeriodStatement=null;}
 },true);
 const previousReportsPage=window.driverWorkReportsPage;
 if(typeof previousReportsPage==='function'&&!previousReportsPage.__fix541){
  const wrappedReportsPage=function(){const result=previousReportsPage.apply(this,arguments);try{
   const parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
   const p={};parts.forEach(x=>{if(['year','month','day'].includes(x.type))p[x.type]=x.value;});
   const today=fa(p.year+'٫'+p.month+'٫'+p.day);
   ['dwReportFrom','dwReportTo'].forEach(id=>{const el=document.getElementById(id);if(el){el.type='text';el.value=today;el.placeholder='تاریخ شمسی';el.setAttribute('lang','fa');if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);normalizeSearchDate(el);setTimeout(()=>normalizeSearchDate(el),80);}});
   window.buildDriverReport();
  }catch(err){console.error('FIX541 Persian date defaults failed',err);}return result;};
  wrappedReportsPage.__fix541=true;window.driverWorkReportsPage=wrappedReportsPage;
 }
})();
"""

def patch(data):
    s=data.decode("utf-8")
    marker="/* FIX541: bind the active driver report buttons"
    if marker in s:
        s=s[:s.index(marker)].rstrip()+"\n\n"
    s+=PATCH.strip()+"\n"
    return s.encode("utf-8")

for p in TARGETS:
    p.write_bytes(patch(p.read_bytes()))
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}) != 1:
    raise SystemExit("FIX541 runtime mirrors differ")
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    for marker in ("FIX541: bind the active driver report buttons","window.driverWorkReportPrint=printSelected","window.buildDriverReport=function"):
        if marker not in s:
            raise SystemExit("FIX541 audit marker missing: "+marker)
print("FIX541 applied: active driver report uses filtered daily records; print and summary are connected.")
