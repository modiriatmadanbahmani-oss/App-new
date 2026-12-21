#!/usr/bin/env python3
from pathlib import Path
import hashlib

ROOT=Path('.')
JS=r"""
/* FIX533: validate Jalali report dates and restore the approved A4 loading report sheet while retaining driver folders. */
(function fix533LoadingReportDateAndPrint(){
 if(window.__FIX533_LOADING_REPORT_DATE_PRINT__)return;
 window.__FIX533_LOADING_REPORT_DATE_PRINT__=true;
 const latin=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const norm=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200e\u200f]/g,' ').replace(/\s+/g,' ').trim();
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function persianParts(date){
  const formats=['en-US-u-ca-persian-nu-latn','fa-IR-u-ca-persian-nu-latn'];
  for(const locale of formats){
   try{
    const parts=new Intl.DateTimeFormat(locale,{year:'numeric',month:'2-digit',day:'2-digit',timeZone:'UTC'}).formatToParts(date);
    const get=t=>parts.find(p=>p.type===t)?.value;
    const y=Number(latin(get('year'))),m=Number(latin(get('month'))),d=Number(latin(get('day')));
    if(y>=1200&&y<=1600&&m>=1&&m<=12&&d>=1&&d<=31)return {y,m,d};
   }catch(e){}
  }
  return null;
 }
 function parseDate(v){
  const s=latin(v).trim();
  if(!s)return null;
  let m=s.match(/^(\d{4})[-\/.](\d{1,2})[-\/.](\d{1,2})$/);
  if(!m){
   const digits=s.replace(/\D/g,'');
   if(digits.length===8)m=[digits,digits.slice(0,4),digits.slice(4,6),digits.slice(6,8)];
  }
  if(!m)return null;
  let y=+m[1],mo=+m[2],d=+m[3];
  if(y>=1300&&y<=1600){
   if(mo<1||mo>12||d<1||d>(mo<=6?31:mo<=11?30:30))return null;
   return {y,m:mo,d};
  }
  if(y>=1900&&y<=2200&&mo>=1&&mo<=12&&d>=1&&d<=31){
   const date=new Date(Date.UTC(y,mo-1,d));
   if(date.getUTCFullYear()!==y||date.getUTCMonth()!==mo-1||date.getUTCDate()!==d)return null;
   return persianParts(date);
  }
  return null;
 }
 const dateKey=v=>{const p=parseDate(v);return p?String(p.y).padStart(4,'0')+String(p.m).padStart(2,'0')+String(p.d).padStart(2,'0'):''};
 const dateText=v=>{const p=parseDate(v);return p?fa(String(p.y).padStart(4,'0')+'/'+String(p.m).padStart(2,'0')+'/'+String(p.d).padStart(2,'0')):'—'};
 const read=()=>{try{const x=window.load?.('records:ثبت بارگیری');if(Array.isArray(x))return x}catch(e){}try{const x=JSON.parse(localStorage.getItem('records:ثبت بارگیری')||'[]');return Array.isArray(x)?x:[]}catch(e){return []}};
 const driver=r=>norm(r['نام و نام خانوادگی راننده']||r['نام راننده']||[r['نام'],r['نام خانوادگی']].filter(Boolean).join(' '))||'بدون نام';
 const weight=r=>{const n=Number(latin(r['وزن بار']??r['وزن خالص']??'').replace(/[,،٬\s]/g,'').replace(/[^\d.-]/g,''));return Number.isFinite(n)?n:0};
 const fmt=n=>fa(Math.round(n).toLocaleString('en-US'));
 function plate(r){
  const dig=v=>latin(v).replace(/[^\d]/g,'');
  const letter=String(r.plateLetter||'').trim()||String(r['حرف پلاک']||'').trim();
  let left=dig(r.plateLeft||r['شماره پلاک']||''),mid=dig(r.plateMiddle||''),right=dig(r.plateRight||'');
  let ch=letter;
  if(!(left&&mid&&right&&ch)){
   const raw=norm(r['شماره پلاک']||r.plate||'').replace(/ایران/gi,' ');
   const a=latin(raw).match(/(\d{2})\s*(\d{3})\s*([^\d\s]+)\s*(\d{2})/);
   const b=latin(raw).match(/(\d{2})\s*([^\d\s]+)\s*(\d{3})\s*(\d{2})/);
   const m=a||b;
   if(m){left=m[1];ch=m[3]&&a?m[3]:m[2];mid=a?m[2]:m[3];right=a?m[4]:m[4]}
  }
  if(left&&mid&&right&&ch)return 'ایران '+fa(right.padStart(2,'0'))+' - '+fa(mid.padStart(3,'0'))+ch+fa(left.padStart(2,'0'));
  return fa(String(r['شماره پلاک']||r.plate||'—').replace(/ایران/gi,'').trim())||'—';
 }
 function plateHtml(r){const value=plate(r);const m=value.match(/^ایران\s+([۰-۹]{2})\s*-\s*([۰-۹]{3})([^\d۰-۹\s])([۰-۹]{2})$/);if(!m)return esc(value);return '<span class="f533-plate-html"><span dir="rtl">ایران</span><span dir="ltr">'+m[1]+'</span><span dir="ltr">-</span><span dir="ltr">'+m[2]+'</span><span dir="rtl">'+m[3]+'</span><span dir="ltr">'+m[4]+'</span></span>';} 
 const css='.f533-plate{direction:ltr!important;unicode-bidi:isolate!important;text-align:center!important;white-space:nowrap!important}.f533-plate-html{font-size:8pt!important;display:inline-flex!important;flex-direction:row!important;direction:ltr!important;unicode-bidi:isolate!important;align-items:center;justify-content:center;gap:1mm;white-space:nowrap}.f533-plate-html span{display:inline-block;direction:ltr!important;unicode-bidi:isolate!important;white-space:nowrap}.f533-plate-html span:first-child,.f533-plate-html span:nth-child(5){direction:rtl!important}@page{size:A4 portrait;margin:0}*{box-sizing:border-box}html,body{margin:0;padding:0;direction:rtl;background:#f7f9f6;color:#173f35;font-family:"Vazirmatn","IRANSans","Tahoma",sans-serif}.f531-page{width:210mm;height:297mm;margin:0 auto 8mm;padding:6mm;background:#f7f9f6;border:1px solid #d5e0da;border-radius:5mm;position:relative;overflow:hidden;break-after:page}.f531-page:last-child{break-after:auto}.f531-head{height:25mm;background:#176d5c;color:#fff;border-radius:4mm;text-align:center;padding:5mm 4mm 3mm}.f531-head h1{font-size:19pt;line-height:1.35;margin:0;font-weight:800}.f531-head p{font-size:11pt;margin:2mm 0 0;color:#e5f2ed}.f531-summary{height:17mm;margin:4mm 5mm 4.5mm;border:1px solid #c6d7ce;border-radius:2.5mm;background:#fff;display:grid;grid-template-columns:1fr 1fr;align-items:center;text-align:center;font-size:12pt;font-weight:800}.f531-summary>div+div{border-right:1px solid #b8c9c1}.f531-table-wrap{margin:0 5mm}.f531-table{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;font-size:9pt;text-align:center;color:#263c35}.f531-table th{height:17mm;background:#e6f1ed;color:#155444;font-weight:800;border-left:1px solid #c1d0c9;padding:2mm 1mm}.f531-table td{height:14mm;background:#fff;border-left:1px solid #c7d4ce;border-bottom:1px solid #c7d4ce;padding:2mm 1mm;overflow-wrap:anywhere}.f531-table tbody tr:first-child td{border-top:1.4px solid #176d5c}.f531-table tbody tr:last-child td{border-bottom:1.4px solid #176d5c}.f531-signs{position:absolute;left:11mm;right:11mm;bottom:37mm;display:grid;grid-template-columns:1fr 1fr;gap:15mm;text-align:center;color:#155444;font-size:11pt;font-weight:800}.f531-signs span{display:block;border-bottom:1px solid #91aaa0;height:12mm;margin-top:3mm}.f531-foot{position:absolute;bottom:7mm;left:10mm;right:10mm;text-align:center;font-size:7.5pt;color:#85928c}.f533-actions{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.f533-actions button{border:0;border-radius:8px;padding:11px 16px;background:#176d5c;color:#fff;font:700 14px Tahoma}.f533-date-error{color:#a33;padding:8px 0;font-size:13px} @media print{html,body{background:#fff}.f531-page{margin:0;border:0;border-radius:0}.f533-actions{display:none}}';
 function makePage(rows,offset,count,total){
  const body=rows.map((r,i)=>'<tr><td>'+fa(offset+i+1)+'</td><td>'+esc(dateText(r['تاریخ']||r._date))+'</td><td>'+esc(driver(r))+'</td><td>'+esc(r['معدن']||'—')+'</td><td>'+esc(r['مقصد بارگیری']||'—')+'</td><td class="f533-plate">'+plateHtml(r)+'</td><td>'+esc(r['نوع بار']||'—')+'</td><td>'+fmt(weight(r))+'</td></tr>').join('');
  return '<section class="f531-page"><header class="f531-head"><h1>گروه صنعتی و معدنی گوهر زمین ایران</h1><p>سامانه مدیریت هوشمند معادن</p></header><div class="f531-summary"><div>تعداد بارگیری: '+fa(count.toLocaleString('en-US'))+'</div><div>جمع کل بارگیری‌ها: '+fmt(total)+' کیلوگرم</div></div><div class="f531-table-wrap"><table class="f531-table"><thead><tr><th>ردیف</th><th>تاریخ</th><th>راننده</th><th>معدن</th><th>مقصد</th><th>پلاک</th><th>نوع بار</th><th>وزن خالص</th></tr></thead><tbody>'+(body||'<tr><td colspan="8">بارگیری‌ای ثبت نشده است</td></tr>')+'</tbody></table></div><div class="f531-signs"><div>امضای کارفرمایان<span></span></div><div>امضای راننده بارگیری<span></span></div></div><footer class="f531-foot">سامانه مدیریت هوشمند معادن</footer></section>';
 }
 function showReport(){
  const root=document.getElementById('view');if(!root)return;
  const f=root.querySelector('#f531From')?.value||'',t=root.querySelector('#f531To')?.value||'',dn=root.querySelector('#f531Driver')?.value||'',ds=root.querySelector('#f531Dest')?.value||'';
  const from=dateKey(f),to=dateKey(t);
  const results=root.querySelector('#f531Results');
  if((f&&!from)||(t&&!to)){results.innerHTML='<div class="f533-date-error">تاریخ واردشده معتبر نیست. تاریخ را به‌صورت سال/ماه/روز شمسی با ماه ۱ تا ۱۲ انتخاب کنید.</div>';return}
  if(from&&to&&from>to){results.innerHTML='<div class="f533-date-error">تاریخ شروع بازه نباید بعد از تاریخ پایان باشد.</div>';return}
  const rows=read().filter(r=>{const d=dateKey(r['تاریخ']||r._date);return(!dn||driver(r)===dn)&&(!ds||norm(r['مقصد بارگیری'])===ds)&&(!from||(d&&d>=from))&&(!to||(d&&d<=to))});
  window._filteredReport=rows;window._reportData=rows;window._reportName='گزارش بارگیری';
  const groups=new Map();rows.forEach(r=>{const n=driver(r);if(!groups.has(n))groups.set(n,[]);groups.get(n).push(r)});
  const total=rows.reduce((s,r)=>s+weight(r),0);
  const folders=[...groups.entries()].sort((a,b)=>a[0].localeCompare(b[0],'fa')).map(([name,list])=>'<details class="f532-folder"><summary><span class="f532-folder-icon">📁</span><span class="f532-folder-name">'+esc(name)+'</span><span class="f532-folder-meta">'+fa(list.length)+' بارگیری · '+fmt(list.reduce((s,r)=>s+weight(r),0))+' کیلوگرم</span></summary><div class="f532-folder-content"><div class="f532-table-wrap"><table><thead><tr><th>ردیف</th><th>تاریخ</th><th>معدن</th><th>مقصد</th><th>پلاک</th><th>نوع بار</th><th>وزن خالص</th></tr></thead><tbody>'+list.map((r,i)=>'<tr><td>'+fa(i+1)+'</td><td>'+esc(dateText(r['تاریخ']||r._date))+'</td><td>'+esc(r['معدن']||'—')+'</td><td>'+esc(r['مقصد بارگیری']||'—')+'</td><td class="f532-plate">'+esc(plate(r))+'</td><td>'+esc(r['نوع بار']||'—')+'</td><td>'+fmt(weight(r))+'</td></tr>').join('')+'</tbody></table></div></div></details>').join('');
  results.innerHTML='<div class="f532-summary"><b>تعداد رانندگان: '+fa(groups.size)+'</b><b>تعداد بارگیری: '+fa(rows.length)+'</b><b>جمع وزن: '+fmt(total)+' کیلوگرم</b></div><div class="f532-folders">'+(folders||'<div class="f532-empty">گزارشی برای فیلترهای انتخاب‌شده وجود ندارد.</div>')+'</div><div class="f533-actions"><button type="button" id="f533PrintA4">چاپ / PDF با قالب تأییدشده A4</button></div>';
  root.querySelector('#f533PrintA4').onclick=()=>{
   if(!rows.length){window.appToast?.('گزارشی برای چاپ وجود ندارد');return}
   const chunks=[];for(let i=0;i<rows.length;i+=12)chunks.push(rows.slice(i,i+12));
   const pages=chunks.map((a,i)=>makePage(a,i*12,rows.length,total)).join('');
   const doc='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش بارگیری</title><style>'+css+'</style></head><body>'+pages+'</body></html>';
   if(window.MinePrint?.printHtml){window.MinePrint.printHtml(doc);return}
   const w=window.open('','_blank');if(!w){alert('اجازه بازشدن صفحه چاپ را فعال کنید');return}w.document.open();w.document.write(doc);w.document.close();setTimeout(()=>{w.focus();w.print()},500);
  };
 }
 document.addEventListener('click',function(e){
  const b=e.target?.closest?.('#f531Show');if(!b)return;
  e.preventDefault();e.stopImmediatePropagation();showReport();
 },true);
 const style=document.createElement('style');style.id='f533LoadingReportCss';style.textContent=css;if(!document.getElementById(style.id))document.head.appendChild(style);
})();
"""
paths=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
if not all(p.is_file() for p in paths):raise SystemExit('FIX533 runtime patch mirrors missing')
for p in paths:
 s=p.read_text(encoding='utf-8')
 if 'FIX533: validate Jalali report dates' not in s:p.write_text(s.rstrip()+'\n\n'+JS.strip()+'\n',encoding='utf-8')
for name in ('app.js','patches.js','persist.js','index.html','style.css','sw.js'):
 ps=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app/src/main/assets/www'/name]
 if all(p.is_file() for p in ps) and len({hashlib.sha256(p.read_bytes()).hexdigest() for p in ps})!=1:raise SystemExit('FIX533 runtime mirrors differ: '+name)
print('FIX533 applied: Jalali dates validated and normalized; approved A4 layout restored with driver folders and Persian plate.')
