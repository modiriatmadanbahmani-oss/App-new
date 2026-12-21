#!/usr/bin/env python3
from pathlib import Path
import hashlib
JS = r"""
/* FIX531: A4 loading report sheet matching the approved reference layout. */
(function fix531LoadingReportA4(){
 if(window.__FIX531_LOADING_REPORT_A4__)return;window.__FIX531_LOADING_REPORT_A4__=true;
 const norm=s=>String(s??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200e\u200f]/g,' ').replace(/\s+/g,' ').trim();
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const latin=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const read=()=>{try{let x=window.load?.('records:ثبت بارگیری');if(Array.isArray(x))return x}catch(e){}try{let x=JSON.parse(localStorage.getItem('records:ثبت بارگیری')||'[]');return Array.isArray(x)?x:[]}catch(e){return []}};
 const driver=r=>norm(r['نام و نام خانوادگی راننده']||r['نام راننده']||[r['نام'],r['نام خانوادگی']].filter(Boolean).join(' '))||'—';
 const weight=r=>{let n=Number(latin(r['وزن بار']??r['وزن خالص']??'').replace(/[,،\s]/g,'').replace(/[^\d.-]/g,''));return Number.isFinite(n)?n:0};
 const fmt=n=>fa(Math.round(n).toLocaleString('en-US'));
 const dateKey=v=>{let m=latin(v).match(/(1[34]\d{2}|20\d{2})\D+(\d{1,2})\D+(\d{1,2})/);return m?m[1]+String(m[2]).padStart(2,'0')+String(m[3]).padStart(2,'0'):''};
 const dateText=r=>fa(r['تاریخ']||r._date||'—');
 const plate=r=>r['شماره پلاک']||[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].filter(Boolean).join(' ')||'—';
 const css='@page{size:A4 portrait;margin:0}*{box-sizing:border-box}html,body{margin:0;padding:0;direction:rtl;background:#f7f9f6;color:#173f35;font-family:"Vazirmatn","IRANSans","Tahoma",sans-serif}.f531-page{width:210mm;height:297mm;margin:0 auto 8mm;padding:6mm;background:#f7f9f6;border:1px solid #d5e0da;border-radius:5mm;position:relative;overflow:hidden;break-after:page}.f531-page:last-child{break-after:auto}.f531-head{height:25mm;background:#176d5c;color:#fff;border-radius:4mm;text-align:center;padding:5mm 4mm 3mm}.f531-head h1{font-size:19pt;line-height:1.35;margin:0;font-weight:800}.f531-head p{font-size:11pt;margin:2mm 0 0;color:#e5f2ed}.f531-summary{height:17mm;margin:4mm 5mm 4.5mm;border:1px solid #c6d7ce;border-radius:2.5mm;background:#fff;display:grid;grid-template-columns:1fr 1fr;align-items:center;text-align:center;font-size:12pt;font-weight:800}.f531-summary>div+div{border-right:1px solid #b8c9c1}.f531-table-wrap{margin:0 5mm}.f531-table{width:100%;border-collapse:separate;border-spacing:0;table-layout:fixed;font-size:9pt;text-align:center;color:#263c35}.f531-table th{height:17mm;background:#e6f1ed;color:#155444;font-weight:800;border-left:1px solid #c1d0c9;padding:2mm 1mm}.f531-table td{height:14mm;background:#fff;border-left:1px solid #c7d4ce;border-bottom:1px solid #c7d4ce;padding:2mm 1mm;overflow-wrap:anywhere}.f531-table tbody tr:first-child td{border-top:1.4px solid #176d5c}.f531-table tbody tr:last-child td{border-bottom:1.4px solid #176d5c}.f531-signs{position:absolute;left:11mm;right:11mm;bottom:37mm;display:grid;grid-template-columns:1fr 1fr;gap:15mm;text-align:center;color:#155444;font-size:11pt;font-weight:800}.f531-signs span{display:block;border-bottom:1px solid #91aaa0;height:12mm;margin-top:3mm}.f531-foot{position:absolute;bottom:7mm;left:10mm;right:10mm;text-align:center;font-size:7.5pt;color:#85928c}.f531-actions{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.f531-actions button{border:0;border-radius:8px;padding:11px 16px;background:#176d5c;color:white;font:700 14px Tahoma}.f531-screen-table{overflow:auto;background:white;border:1px solid #d1ddd6;border-radius:10px}.f531-screen-table table{min-width:780px;width:100%;border-collapse:collapse;text-align:center}.f531-screen-table th,.f531-screen-table td{border:1px solid #d6e0da;padding:10px 7px}.f531-screen-table th{background:#e6f1ed;color:#155444}@media print{html,body{background:white}.f531-page{margin:0;border:0;border-radius:0}.f531-actions{display:none}}';
 const page=(rows,offset,count,total)=>{let body=rows.map((r,i)=>'<tr><td>'+fa(offset+i+1)+'</td><td>'+esc(dateText(r))+'</td><td>'+esc(driver(r))+'</td><td>'+esc(r['معدن']||'—')+'</td><td>'+esc(r['مقصد بارگیری']||'—')+'</td><td>'+esc(plate(r))+'</td><td>'+esc(r['نوع بار']||'—')+'</td><td>'+fmt(weight(r))+'</td></tr>').join('');return '<section class="f531-page"><header class="f531-head"><h1>گروه صنعتی و معدنی گوهر زمین ایران</h1><p>سامانه مدیریت هوشمند معادن</p></header><div class="f531-summary"><div>تعداد بارگیری: '+fa(count.toLocaleString('en-US'))+'</div><div>جمع کل بارگیری‌ها: '+fmt(total)+' کیلوگرم</div></div><div class="f531-table-wrap"><table class="f531-table"><thead><tr><th>ردیف</th><th>تاریخ</th><th>راننده</th><th>معدن</th><th>مقصد</th><th>پلاک</th><th>نوع بار</th><th>وزن خالص</th></tr></thead><tbody>'+ (body||'<tr><td colspan="8">بارگیری‌ای ثبت نشده است</td></tr>')+'</tbody></table></div><div class="f531-signs"><div>امضای کارفرمایان<span></span></div><div>امضای راننده بارگیری<span></span></div></div><footer class="f531-foot">سامانه مدیریت هوشمند معادن</footer></section>'};
 const old=window.loadingReportsPage;
 window.loadingReportsPage=function(){
  const a=read(),names=[...new Set(a.map(driver).filter(x=>x!=='—'))].sort((x,y)=>x.localeCompare(y,'fa')),dests=[...new Set(a.map(r=>norm(r['مقصد بارگیری'])).filter(Boolean))].sort((x,y)=>x.localeCompare(y,'fa')),root=document.getElementById('view');
  if(!root){if(typeof old==='function')return old.apply(this,arguments);return}
  root.innerHTML='<div class="page"><button class="back" type="button" id="f531Back">بازگشت</button><h2>گزارشات بارگیری</h2><section class="record"><label>از تاریخ</label><input type="date" id="f531From"><label>تا تاریخ</label><input type="date" id="f531To"><label>راننده</label><select id="f531Driver"><option value="">همه رانندگان</option>'+names.map(n=>'<option value="'+esc(n)+'">'+esc(n)+'</option>').join('')+'</select><label>مقصد بارگیری</label><select id="f531Dest"><option value="">همه مقصدها</option>'+dests.map(n=>'<option value="'+esc(n)+'">'+esc(n)+'</option>').join('')+'</select><button class="save" id="f531Show">نمایش گزارش</button></section><div id="f531Results"></div></div>';
  root.querySelector('#f531Back').onclick=()=>window.loadingPage();
  root.querySelector('#f531Show').onclick=()=>{
   const f=root.querySelector('#f531From').value,t=root.querySelector('#f531To').value,from=dateKey(f?new Date(f+'T12:00:00').toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}):''),to=dateKey(t?new Date(t+'T12:00:00').toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}):''),dn=root.querySelector('#f531Driver').value,ds=root.querySelector('#f531Dest').value;
   if(from&&to&&from>to){alert('تاریخ شروع بازه نباید بعد از تاریخ پایان باشد');return}
   const rows=read().filter(r=>{let d=dateKey(r['تاریخ']||r._date);return(!dn||driver(r)===dn)&&(!ds||norm(r['مقصد بارگیری'])===ds)&&(!from||(d&&d>=from))&&(!to||(d&&d<=to))}),total=rows.reduce((s,r)=>s+weight(r),0);
   window._filteredReport=rows;window._reportData=rows;window._reportName='گزارش بارگیری';
   let chunks=[];for(let i=0;i<rows.length;i+=12)chunks.push(rows.slice(i,i+12));if(!chunks.length)chunks.push([]);
   const pages=chunks.map((r,i)=>page(r,i*12,rows.length,total)).join(''),doc='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش بارگیری</title><style>'+css+'</style></head><body>'+pages+'</body></html>';
   const body=rows.map((r,i)=>'<tr><td>'+fa(i+1)+'</td><td>'+esc(dateText(r))+'</td><td>'+esc(driver(r))+'</td><td>'+esc(r['معدن']||'—')+'</td><td>'+esc(r['مقصد بارگیری']||'—')+'</td><td>'+esc(plate(r))+'</td><td>'+esc(r['نوع بار']||'—')+'</td><td>'+fmt(weight(r))+'</td></tr>').join('');
   root.querySelector('#f531Results').innerHTML='<div class="f531-actions"><button type="button" id="f531Print">چاپ و گزارش A4</button><button type="button" id="f531Pdf">اشتراک‌گذاری PDF</button></div><div class="f531-screen-table"><table><thead><tr><th>ردیف</th><th>تاریخ</th><th>راننده</th><th>معدن</th><th>مقصد</th><th>پلاک</th><th>نوع بار</th><th>وزن خالص</th></tr></thead><tbody>'+ (body||'<tr><td colspan="8">گزارشی برای فیلترهای انتخاب‌شده وجود ندارد.</td></tr>')+'</tbody></table></div>';
   root.querySelector('#f531Print').onclick=()=>{if(!rows.length){notify('گزارشی برای چاپ وجود ندارد');return}if(window.MinePrint?.printHtml){window.MinePrint.printHtml(doc);return}let w=window.open('','_blank');if(!w){alert('اجازه بازشدن صفحه چاپ را فعال کنید');return}w.document.write(doc);w.document.close()};
   root.querySelector('#f531Pdf').onclick=()=>{if(!rows.length){notify('گزارشی برای ارسال وجود ندارد');return}if(window.MinePrint?.sharePdf){let stamp=new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/[\/]/g,'-');window.MinePrint.sharePdf(doc,'گزارش-بارگیری-'+stamp+'.pdf')}else notify('اشتراک‌گذاری PDF در این نسخه در دسترس نیست')};
  };
 };
 const st=document.createElement('style');st.id='f531LoadingReportCss';st.textContent=css;if(!document.getElementById(st.id))document.head.appendChild(st);
})();
"""
paths=[Path('patches.js'),Path('WEB_VERSION/patches.js'),Path('app/src/main/assets/www/patches.js')]
if not all(p.is_file() for p in paths):raise SystemExit('FIX531 runtime patches.js mirror missing')
for p in paths:
 s=p.read_text(encoding='utf-8')
 if 'FIX531: A4 loading report sheet matching the approved reference layout.' not in s:p.write_text(s.rstrip()+'\n\n'+JS.strip()+'\n',encoding='utf-8')
for name in ('patches.js','app.js','persist.js','index.html','style.css','sw.js'):
 ps=[Path(name),Path('WEB_VERSION')/name,Path('app/src/main/assets/www')/name]
 if all(p.is_file() for p in ps) and len({hashlib.sha256(p.read_bytes()).hexdigest() for p in ps})!=1:raise SystemExit('FIX531 runtime mirror mismatch: '+name)
print('FIX531 applied: branded A4 loading report with totals, RTL table and signature lines.')
