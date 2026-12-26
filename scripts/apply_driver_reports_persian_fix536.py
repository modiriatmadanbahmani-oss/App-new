from pathlib import Path
import hashlib

ROOT=Path(".")
TARGETS=[ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX536: patches.js runtime mirrors missing")

PATCH=r"""
/* FIX536: only driver work, driver period report and driver-history print refinements. */
(function fix536DriverReportsAndPersianPrint(){
 if(window.__FIX536_DRIVER_REPORTS__)return;
 window.__FIX536_DRIVER_REPORTS__=true;
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]).replace(/[٠-٩]/g,d=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const clean=s=>String(s??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').trim();
 const num=v=>{const n=Number(en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const money=v=>fa(Math.round(num(v)).toLocaleString('en-US'));
 const esc=v=>String(v??'—').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const todayJalali=()=>{const p=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()),o={};p.forEach(x=>o[x.type]=x.value);return fa(o.year+'٫'+o.month+'٫'+o.day)};
 const jalaliDate=v=>{
  const raw=en(v).replace(/[\/\-٫]/g,'.').trim();
  const m=raw.match(/(1[34]\d{2})[.](\d{1,2})[.](\d{1,2})/);
  if(m)return fa(m[1])+'٫'+fa(m[2].padStart(2,'0'))+'٫'+fa(m[3].padStart(2,'0'));
  const g=raw.match(/(19\d{2}|20\d{2})[.](\d{1,2})[.](\d{1,2})/);
  if(g){const d=new Date(+g[1],+g[2]-1,+g[3],12);return new Intl.DateTimeFormat('fa-IR-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).format(d).replace(/\//g,'٫').replace(/\s/g,'');}
  return fa(raw.replace(/[\/\-\.]/g,'٫'));
 };
 const dateKey=v=>en(jalaliDate(v)).replace(/[.\/\-٫]/g,'');
 const totalMinutes=rows=>rows.reduce((s,r)=>s+Math.max(0,num(r['کارکرد خالص (دقیقه)'])||num(r['کارکرد خالص دقیقه'])),0);
 const totalMoney=rows=>rows.reduce((s,r)=>s+num(r['مبلغ کارکرد برآوردی']),0);
 const duration=m=>fa(Math.floor(m/60))+' ساعت و '+fa(m%60)+' دقیقه';
 function reportDefaults(){
  const page=document.querySelector('#view .page.fix528Reports');
  if(page){page.scrollTop=0;page.style.paddingTop='30px';page.style.scrollPaddingTop='30px';}
  const root=document.getElementById('view');if(root)root.scrollTop=0;
  const a=document.getElementById('dwReportFrom'),b=document.getElementById('dwReportTo');
  if(!a||!b)return;
  const today=todayJalali();
  [a,b].forEach(el=>{
   el.type='text';el.placeholder='۱۴۰۵٫۰۱٫۰۱';el.dir='rtl';el.style.direction='rtl';el.style.textAlign='right';
   const raw=en(el.value||'').trim();
   if(!raw||/^(19|20)\d{2}\D+\d{1,2}\D+\d{1,2}$/.test(raw)||!/^1[34]\d{2}\D+\d{1,2}\D+\d{1,2}$/.test(raw))el.value=today;
   el.value=String(el.value).replace(/[\/.-]/g,'٫');
   el.setAttribute('value',el.value);
   if(!el.dataset.fix537DateFormat){
    el.dataset.fix537DateFormat='1';
    ['input','change'].forEach(evt=>el.addEventListener(evt,()=>{el.value=String(el.value).replace(/[\/.-]/g,'٫');el.setAttribute('value',el.value)}));
   }
   if(typeof window.fix163Calendar==='function')window.fix163Calendar(el);
  });
  window.scrollTo(0,0);
 }
 const originalPage=window.driverWorkReportsPage;
 if(typeof originalPage==='function'&&!originalPage.__fix536){
  const wrapped=function(){const out=originalPage.apply(this,arguments);setTimeout(reportDefaults,0);setTimeout(reportDefaults,80);setTimeout(reportDefaults,220);return out};
  wrapped.__fix536=true;window.driverWorkReportsPage=wrapped;
 }
 function summaryCard(g,from,to){
  const card=document.createElement('section');card.className='fix536DriverSummary';
  card.innerHTML='<div class="fix536FolderHead"><span class="fix536FolderIcon">📁</span><h3>پوشه سوابق راننده</h3></div><div class="fix536SummaryGrid">'+
   '<div><span>تعداد ثبت‌ها</span><strong>'+fa(g.works.length)+'</strong></div>'+
   '<div><span>مجموع ساعات کاری</span><strong>'+duration(g.minutes)+'</strong></div>'+
   '<div><span>جمع مبلغ کارکرد ساعتی</span><strong>'+money(g.total)+' تومان</strong></div>'+
   '<div><span>بازه تاریخی</span><strong>'+jalaliDate(from)+' تا '+jalaliDate(to)+'</strong></div></div>';
  return card;
 }
 function decorateSummary(){
  const statement=window._driverPeriodStatement,host=document.getElementById('dwReportRows');
  if(!statement||!host)return;
  host.querySelectorAll('.fix536DriverSummary').forEach(x=>x.remove());
  const selected=document.getElementById('dwReportDriver')?.value||'';
  if(!selected)return;
  const g=(statement.reports||[]).find(x=>clean(x.name)===clean(selected));
  if(!g)return;
  g.minutes=totalMinutes(g.works||[]);g.total=totalMoney(g.works||[]);
  host.appendChild(summaryCard(g,statement.from,statement.to));
 }
 const oldBuild=window.buildDriverReport;
 if(typeof oldBuild==='function'&&!oldBuild.__fix536){
  const wrapped=function(){
   const a=document.getElementById('dwReportFrom'),b=document.getElementById('dwReportTo');
   const shownA=a?.value||'',shownB=b?.value||'';
   if(a)a.value=shownA.replace(/٫/g,'.');
   if(b)b.value=shownB.replace(/٫/g,'.');
   const out=oldBuild.apply(this,arguments);
   if(a)a.value=shownA;if(b)b.value=shownB;
   if(window._driverPeriodStatement){window._driverPeriodStatement.from=shownA;window._driverPeriodStatement.to=shownB}
   setTimeout(decorateSummary,0);return out;
  };
  wrapped.__fix536=true;window.buildDriverReport=wrapped;
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='dwReportDriver')setTimeout(decorateSummary,0);
 },true);
 const originalPrint=window.reportPrint;
 function printCurrentDetail(){
  const page=document.querySelector('#view #driverWorkDetailPage,#view .fix524DriverWorkDetail');
  if(!page)return false;
  const pairs=[...page.querySelectorAll('tr')].map(tr=>{
   const cells=[...tr.querySelectorAll('th,td')];if(cells.length<2)return '';
   const k=clean(cells[0].textContent),v=cells.slice(1).map(x=>clean(x.textContent)).join(' ');
   const value=/مبلغ|هزینه|قیمت|جمع/.test(k)?money(v):/تاریخ/.test(k)?jalaliDate(v):fa(v);
   return '<tr><th>'+esc(k)+'</th><td>'+esc(value)+'</td></tr>';
  }).filter(Boolean).join('');
  if(!pairs)return false;
  const title=page.querySelector('h2')?.textContent||'جزئیات کارکرد راننده';
  const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>'+esc(title)+'</title><style>@page{size:A4 portrait;margin:4mm}*{box-sizing:border-box}html,body{margin:0;padding:0}body{font-family:Tahoma,"Vazirmatn",Arial,sans-serif;font-size:10pt;line-height:1.6;color:#17231e}header{text-align:center;border-bottom:2px solid #263f34;padding:2mm 0 3mm;margin-bottom:4mm}header h1{font-size:16pt;margin:0}header div{font-size:10pt}h2{text-align:center;font-size:13pt;margin:3mm 0 5mm}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{border:1px solid #7d8982;padding:3mm;text-align:right;overflow-wrap:anywhere}th{width:34%;background:#eef2ef;font-weight:bold}@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head><body><header><h1>شرکت صنعتی و معدنی گوهر زمین ایران</h1><div>سامانه مدیریت هوشمند معادن</div></header><h2>'+esc(title)+'</h2><table>'+pairs+'</table></body></html>';
  if(window.MinePrint?.printHtml){window.MinePrint.printHtml(html);return true;}
  const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد');return true;}
  w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print()},400);return true;
 }
 function printSelectedDriver(){
  const st=window._driverPeriodStatement,sel=document.getElementById('dwReportDriver')?.value||'';
  const g=(st?.reports||[]).find(x=>clean(x.name)===clean(sel));
  if(!g)return false;
  const works=[...(g.works||[])].sort((a,b)=>dateKey(a['تاریخ']||a._date).localeCompare(dateKey(b['تاریخ']||b._date)));
  const rows=works.map((r,i)=>{
   const date=jalaliDate(r['تاریخ']||r._date);
   const start=r['شروع']||r['ساعت شروع کار']||'—';
   const breakfast=r['صبحانه']||r['تایم صبحانه']||'۰';
   const repair=r['تعمیر']||r['تعمیرات']||'۰';
   const fine=r['جریمه']||'۰';
   const lunch=r['ناهار']||r['تایم ناهار']||'۰';
   const end=r['پایان']||r['ساعت پایان کار']||'—';
   const minutes=num(r['کارکرد خالص (دقیقه)'])||num(r['کارکرد خالص دقیقه']);
   const daily=r['کارکرد خالص']||duration(minutes);
   return '<tr><td>'+fa(i+1)+'</td><td>'+esc(date)+'</td><td>'+esc(fa(start))+'</td><td>'+esc(fa(breakfast))+'</td><td>'+esc(fa(repair))+'</td><td>'+esc(fa(fine))+'</td><td>'+esc(fa(lunch))+'</td><td>'+esc(fa(end))+'</td><td>'+esc(fa(daily))+'</td></tr>';
  }).join('');
  const mins=totalMinutes(works),amount=totalMoney(works);
  const from=jalaliDate(st.from),to=jalaliDate(st.to);
  const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش کارکرد راننده</title><style>'+
   '@page{size:A4 landscape;margin:4mm}*{box-sizing:border-box}html,body{margin:0;padding:0}body{font-family:Tahoma,"Vazirmatn",Arial,sans-serif;color:#17231e;font-size:9pt;line-height:1.55;direction:rtl}header{text-align:center;border-bottom:2px solid #263f34;padding:2mm 0 3mm;margin-bottom:3mm}header h1{font-size:15pt;margin:0 0 1mm}header div{font-size:10pt}h2{text-align:center;font-size:12pt;margin:2mm 0}.period{text-align:center;font-weight:bold;margin:2mm 0 3mm}.summary{display:flex;justify-content:space-between;gap:3mm;margin:2mm 0 4mm}.summary div{border:1px solid #9aa79f;border-radius:2mm;padding:2mm;flex:1;text-align:center}.summary b{display:block;margin-bottom:1mm}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{border:1px solid #718078;padding:2mm 1mm;text-align:center;overflow-wrap:anywhere;font-size:8pt}thead th{background:#e8eee9;font-weight:bold}tbody tr:nth-child(even){background:#f7f9f7}.total{margin-top:3mm;font-weight:bold;text-align:left}.signs{display:flex;gap:10mm;margin-top:8mm;page-break-inside:avoid}.signs div{flex:1;text-align:center;border-top:1px solid #333;padding-top:2mm}@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}'+
   '</style></head><body><header><h1>شرکت صنعتی و معدنی گوهر زمین ایران</h1><div>سامانه مدیریت هوشمند معادن</div></header>'+
   '<h2>گزارش کارکرد راننده '+esc(g.name)+' از تاریخ '+esc(from)+' تا '+esc(to)+'</h2><div class="period">بازه گزارش: '+esc(from)+' تا '+esc(to)+'</div>'+
   '<div class="summary"><div><b>تعداد ثبت‌ها</b>'+fa(works.length)+'</div><div><b>مجموع ساعات کاری</b>'+duration(mins)+'</div><div><b>جمع مبلغ کارکرد ساعتی</b>'+money(amount)+' تومان</div></div>'+
   '<table><thead><tr><th>ردیف</th><th>تاریخ</th><th>ساعت شروع کار</th><th>تایم صبحانه</th><th>تعمیرات</th><th>جریمه</th><th>تایم ناهار</th><th>ساعت پایان کار</th><th>جمع کارکرد روز</th></tr></thead><tbody>'+
   (rows||'<tr><td colspan="9">در بازه انتخاب‌شده سابقه‌ای ثبت نشده است.</td></tr>')+'</tbody></table><div class="total">جمع مبلغ کارکرد: '+money(amount)+' تومان</div>'+
   '<div class="signs"><div>امضاء راننده</div><div>امضاء کارفرمایان</div></div></body></html>';
  if(window.MinePrint?.printHtml){window.MinePrint.printHtml(html);return true;}
  const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد؛ مجوز پنجره بازشو را بررسی کنید.');return true;}
  w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print()},400);return true;
 }
 window.reportPrint=function(){if(printCurrentDetail())return;if(printSelectedDriver())return;return typeof originalPrint==='function'?originalPrint.apply(this,arguments):undefined};
 document.addEventListener('click',e=>{const b=e.target?.closest?.('button,a,[role=button]');if(!b)return;const page=b.closest('#driverWorkDetailPage,.fix524DriverWorkDetail');if(!page)return;if(/چاپ|PDF|ذخیره PDF/.test(clean(b.textContent))){e.preventDefault();e.stopImmediatePropagation();printCurrentDetail()}},true);
 function normalizeDetailNumbers(){const page=document.querySelector('#view #driverWorkDetailPage,#view .fix524DriverWorkDetail');if(!page)return;page.querySelectorAll('tr').forEach(tr=>{const cells=[...tr.querySelectorAll('th,td')];if(cells.length<2)return;const key=clean(cells[0].textContent),value=cells.slice(1).map(x=>clean(x.textContent)).join(' ');const formatted=/مبلغ|هزینه|قیمت|جمع/.test(key)?money(value):/تاریخ/.test(key)?jalaliDate(value):fa(value);if(cells[1]&&cells[1].textContent!==formatted)cells[1].textContent=formatted})}
 document.addEventListener('click',()=>setTimeout(normalizeDetailNumbers,0),true);
 const detailRoot=document.getElementById('view');if(detailRoot&&!detailRoot.dataset.fix536DetailObserver){detailRoot.dataset.fix536DetailObserver='1';new MutationObserver(()=>normalizeDetailNumbers()).observe(detailRoot,{childList:true,subtree:true,characterData:true})}
 // Driver-history folder detail PDF: Persian digits, grouped prices, Persian dates and clean A4 typography.
 window.fix516PrintSelectedDriver=function(index){
  const g=(window._fix512DriverWorkFolders||[])[index];if(!g){window.appToast?.('پوشه راننده پیدا نشد');return}
  const records=Array.isArray(g.records)?g.records:[];
  if(!records.length){window.appToast?.('سابقه‌ای برای چاپ وجود ندارد');return}
  const fmtValue=(k,v)=>{
   if(/مبلغ|هزینه|جمع|تومان|قیمت/.test(k)){
    const n=num(v);return money(n);
   }
   if(/تاریخ/.test(k))return jalaliDate(v);
   return fa(v);
  };
  const sections=records.map((r,i)=>{
   const items=Object.entries(r||{}).filter(([k,v])=>!k.startsWith('_')&&v!==''&&v!==null&&v!==undefined&&!/امضاء روزانه راننده/.test(k));
   const trs=items.map(([k,v])=>'<tr><th>'+esc(k)+'</th><td>'+esc(fmtValue(k,v))+'</td></tr>').join('');
   return '<section class="day"><h3>ثبت شماره '+fa(i+1)+' ـ '+esc(jalaliDate(r['تاریخ']||r._date||''))+'</h3><table>'+trs+'</table></section>';
  }).join('');
  const amount=totalMoney(records),mins=totalMinutes(records);
  const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>سوابق راننده</title><style>'+
   '@page{size:A4 portrait;margin:4mm}*{box-sizing:border-box}html,body{margin:0;padding:0}body{font-family:Tahoma,"Vazirmatn",Arial,sans-serif;color:#202b31;font-size:9pt;line-height:1.55}header{text-align:center;border-bottom:2px solid #263f34;padding:2mm 0 3mm;margin-bottom:3mm}header h1{font-size:15pt;margin:0}header div{font-size:10pt}h2{text-align:center;font-size:12pt;margin:2mm 0}.meta{display:flex;gap:3mm;margin:3mm 0}.meta div{border:1px solid #9aa79f;padding:2mm;flex:1;text-align:center}.day{margin:0 0 4mm;break-inside:avoid;page-break-inside:avoid}h3{font-size:10pt;background:#edf1ee;padding:2mm;margin:2mm 0}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{border:1px solid #87938c;padding:1.6mm;text-align:right;overflow-wrap:anywhere}th{width:34%;background:#f4f6f4}.signs{display:flex;gap:10mm;margin-top:8mm;break-inside:avoid}.signs div{flex:1;text-align:center;border-top:1px solid #333;padding-top:2mm}@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head><body>'+
   '<header><h1>شرکت صنعتی و معدنی گوهر زمین ایران</h1><div>سامانه مدیریت هوشمند معادن</div></header><h2>سوابق راننده: '+esc(g.name)+'</h2>'+
   '<div class="meta"><div>تعداد ثبت‌ها: '+fa(records.length)+'</div><div>مجموع کارکرد: '+duration(mins)+'</div><div>جمع مبلغ: '+money(amount)+' تومان</div></div>'+sections+
   '<div class="signs"><div>امضاء راننده</div><div>امضاء کارفرمایان</div></div></body></html>';
  if(window.MinePrint?.printHtml){window.MinePrint.printHtml(html);return}
  const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد');return}
  w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print()},400);
 };
 // Persist the weekday in the leave/explanation field when the leave control is checked.
 function jalaliToGregorian(jy,jm,jd){
  jy+=1595;let days=-355668+365*jy+Math.floor(jy/33)*8+Math.floor((jy%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor(--days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}return new Date(gy,gm-1,gd,12);
 }
 const weekdays=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function addLeaveWeekday(r){
  if(!r)return;
  const old=clean(r['مرخصی']);
  const dayNames=['شنبه','یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه'];
  const flagged=clean(r['وضعیت کارکرد']||r['وضعیت روز']||'')==='مرخصی'||!!clean(r['روز مرخصی']||'')||/^(مرخصی|true|on|1)$/i.test(old)||dayNames.includes(old);
  if(!flagged)return;
  const raw=en(r['تاریخ']||'').replace(/[\\/\\-٫]/g,'.'),m=raw.match(/(1[34]\\d{2})[.](\\d{1,2})[.](\\d{1,2})/);
  if(!m)return;
  const d=jalaliToGregorian(+m[1],+m[2],+m[3]),day=weekdays[d.getDay()];
  r['روز مرخصی']=day;r['وضعیت کارکرد']='مرخصی';
  if(!old.includes(day))r['مرخصی']=(/^مرخصی/i.test(old)?old:'مرخصی')+' - '+day;
 }
 const origSave=window.saveDriverWorkRecord||window.saveDriverWork||window.saveWorkRecord;
 if(typeof origSave==='function'&&!origSave.__fix536){
  const wrap=function(){const r=arguments[0];if(r&&typeof r==='object')addLeaveWeekday(r);return origSave.apply(this,arguments)};
  wrap.__fix536=true;
  if(window.saveDriverWorkRecord===origSave)window.saveDriverWorkRecord=wrap;
  else if(window.saveDriverWork===origSave)window.saveDriverWork=wrap;
  else window.saveWorkRecord=wrap;
 }
 // FIX505 stores directly in the submit handler; intercept storage writes only for the driver-work key.
 const nativeSet=Storage.prototype.setItem;
 if(!Storage.prototype.__fix536){
  Storage.prototype.setItem=function(k,v){
   if(k==='records:کارکرد راننده‌ها'){
    try{const rows=JSON.parse(v);if(Array.isArray(rows)){rows.forEach(addLeaveWeekday);v=JSON.stringify(rows)}}catch(e){}
   }
   return nativeSet.call(this,k,v);
  };
  Storage.prototype.__fix536=true;
 }
 const style=document.createElement('style');
 style.textContent='#view .page.fix528Reports{box-sizing:border-box!important;min-height:0!important;height:auto!important;max-height:none!important;overflow-y:auto!important;overflow-x:hidden!important;padding-bottom:calc(120px + env(safe-area-inset-bottom))!important;scroll-padding-bottom:calc(120px + env(safe-area-inset-bottom))!important}#dwReportRows{box-sizing:border-box!important;max-height:none!important;height:auto!important;overflow:visible!important;padding-bottom:20px!important}.fix536DriverSummary{display:block;position:relative;clear:both;width:100%;margin:16px 0 28px;padding:16px;border:1px solid #b9c9bf;border-radius:14px;background:#fff;box-sizing:border-box;overflow:visible}.fix536FolderHead{display:flex;align-items:center;gap:9px;margin:0 0 12px}.fix536FolderIcon{font-size:23px}.fix536DriverSummary h3{margin:0;font-size:16px}.fix536SummaryGrid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.fix536SummaryGrid>div{border:1px solid #e0e6e2;border-radius:8px;padding:10px;min-width:0}.fix536SummaryGrid span{display:block;color:#53645a;font-size:12px}.fix536SummaryGrid strong{display:block;margin-top:5px;font-size:14px;line-height:1.8;overflow-wrap:anywhere}';
 document.head.appendChild(style);
})();
"""
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 marker="FIX536: only driver work, driver period report and driver-history print refinements."
 if marker not in s:s=s.rstrip()+"\n\n"+PATCH.strip()+"\n"
 p.write_text(s,encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX536 runtime patches.js mirrors differ")
for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
 if any(not p.is_file() for p in copies):raise SystemExit("FIX536 missing runtime mirror: "+name)
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1:raise SystemExit("FIX536 runtime mirror mismatch: "+name)
for p in TARGETS:
 t=p.read_text(encoding="utf-8")
 for marker in ("fix536DriverReportsAndPersianPrint","fix516PrintSelectedDriver","addLeaveWeekday","dwReportFrom"):
  if marker not in t:raise SystemExit("FIX536 audit marker missing: "+marker)
print("FIX536 applied: driver-only leave weekday, today defaults, selected-driver summary, daily report print, Persian digits and grouped prices.")
