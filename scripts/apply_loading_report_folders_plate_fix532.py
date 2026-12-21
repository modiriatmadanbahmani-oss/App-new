#!/usr/bin/env python3
from pathlib import Path
import hashlib

ROOT=Path('.')
JS=r"""
/* FIX532: show loading report search results as driver folders and normalize Iranian plate text. */
(function fix532LoadingReportFolders(){
 if(window.__FIX532_LOADING_REPORT_FOLDERS__)return;
 window.__FIX532_LOADING_REPORT_FOLDERS__=true;
 const norm=s=>String(s??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200e\u200f]/g,' ').replace(/\s+/g,' ').trim();
 const latin=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const read=()=>{try{let x=window.load?.('records:ثبت بارگیری');if(Array.isArray(x))return x}catch(e){}try{let x=JSON.parse(localStorage.getItem('records:ثبت بارگیری')||'[]');return Array.isArray(x)?x:[]}catch(e){return []}};
 const driver=r=>norm(r['نام و نام خانوادگی راننده']||r['نام راننده']||[r['نام'],r['نام خانوادگی']].filter(Boolean).join(' '))||'بدون نام';
 const weight=r=>{let n=Number(latin(r['وزن بار']??r['وزن خالص']??'').replace(/[,،\s٬]/g,'').replace(/[^\d.-]/g,''));return Number.isFinite(n)?n:0};
 const fmt=n=>fa(Math.round(n).toLocaleString('en-US'));
 const dateKey=v=>{let m=latin(v).match(/(1[34]\d{2}|20\d{2})\D+(\d{1,2})\D+(\d{1,2})/);return m?m[1]+String(m[2]).padStart(2,'0')+String(m[3]).padStart(2,'0'):''};
 const dateText=r=>fa(r['تاریخ']||r._date||'—');
 function plate(r){
  const toLatin=v=>latin(v).replace(/[ـ–—-]/g,' ').replace(/ایران|IRAN/gi,' ').replace(/\s+/g,' ').trim();
  let left=String(r.plateLeft??'').trim(),letter=String(r.plateLetter??'').trim(),middle=String(r.plateMiddle??'').trim(),right=String(r.plateRight??'').trim();
  const raw=toLatin(r['شماره پلاک']||r.plate||'');
  if(!(left&&letter&&middle&&right)){
   let m=raw.match(/(\d{2})\s*(\d{3})\s*([^\s\d]+)\s*(\d{2})/);
   if(m){left=m[1];middle=m[2];letter=m[3];right=m[4]}
   else {m=raw.match(/(\d{2})\s*([^\s\d]+)\s*(\d{3})\s*(\d{2})/);if(m){left=m[1];letter=m[2];middle=m[3];right=m[4]}}
  }
  if(left&&letter&&middle&&right)return 'ایران '+fa(left)+' '+fa(middle)+letter+fa(right);
  return fa(String(r['شماره پلاک']||r.plate||'—').replace(/ایران/gi,'').trim())||'—';
 }
 function render(){
  const root=document.getElementById('view'),show=root?.querySelector('#f531Show');if(!root||!show)return;
  show.onclick=()=>{
   const f=root.querySelector('#f531From')?.value||'',t=root.querySelector('#f531To')?.value||'',dn=root.querySelector('#f531Driver')?.value||'',ds=root.querySelector('#f531Dest')?.value||'';
   const from=dateKey(f?new Date(f+'T12:00:00').toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}):''),to=dateKey(t?new Date(t+'T12:00:00').toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'}):'');
   if(from&&to&&from>to){alert('تاریخ شروع بازه نباید بعد از تاریخ پایان باشد');return}
   const rows=read().filter(r=>{const d=dateKey(r['تاریخ']||r._date);return(!dn||driver(r)===dn)&&(!ds||norm(r['مقصد بارگیری'])===ds)&&(!from||(d&&d>=from))&&(!to||(d&&d<=to))});
   window._filteredReport=rows;window._reportData=rows;window._reportName='گزارش بارگیری';
   const groups=new Map();
   rows.forEach((r,i)=>{const name=driver(r);if(!groups.has(name))groups.set(name,[]);groups.get(name).push({...r,__f532Index:i})});
   const items=[...groups.entries()].sort((a,b)=>a[0].localeCompare(b[0],'fa'));
   const total=rows.reduce((s,r)=>s+weight(r),0);
   const html=items.map(([name,list],i)=>'<details class="f532-folder"><summary><span class="f532-folder-icon">📁</span><span class="f532-folder-name">'+esc(name)+'</span><span class="f532-folder-meta">'+fa(list.length)+' بارگیری · '+fmt(list.reduce((s,r)=>s+weight(r),0))+' کیلوگرم</span></summary><div class="f532-folder-content"><div class="f532-table-wrap"><table><thead><tr><th>ردیف</th><th>تاریخ</th><th>معدن</th><th>مقصد</th><th>پلاک</th><th>نوع بار</th><th>وزن خالص</th></tr></thead><tbody>'+list.map((r,j)=>'<tr><td>'+fa(j+1)+'</td><td>'+esc(dateText(r))+'</td><td>'+esc(r['معدن']||'—')+'</td><td>'+esc(r['مقصد بارگیری']||'—')+'</td><td class="f532-plate">'+esc(plate(r))+'</td><td>'+esc(r['نوع بار']||'—')+'</td><td>'+fmt(weight(r))+'</td></tr>').join('')+'</tbody></table></div></div></details>').join('');
   root.querySelector('#f531Results').innerHTML='<div class="f532-summary"><b>تعداد رانندگان: '+fa(items.length)+'</b><b>تعداد بارگیری: '+fa(rows.length)+'</b><b>جمع وزن: '+fmt(total)+' کیلوگرم</b></div><div class="f532-folders">'+(html||'<div class="f532-empty">گزارشی برای فیلترهای انتخاب‌شده وجود ندارد.</div>')+'</div>';
  };
 }
 const css='.f532-summary{display:flex;flex-wrap:wrap;justify-content:space-around;gap:10px;padding:13px;margin:12px 0;background:#e6f1ed;border:1px solid #c6d7ce;border-radius:12px;color:#155444}.f532-folders{display:grid;gap:10px;margin:12px 0}.f532-folder{background:#fff;border:1px solid #cbd9d2;border-radius:12px;overflow:hidden}.f532-folder[open]{border-color:#176d5c}.f532-folder summary{display:flex;align-items:center;gap:10px;flex-wrap:wrap;list-style:none;cursor:pointer;padding:15px;color:#174d40;font-weight:700}.f532-folder summary::-webkit-details-marker{display:none}.f532-folder-icon{font-size:23px}.f532-folder-name{flex:1;min-width:120px}.f532-folder-meta{font-size:13px;color:#64766e;font-weight:500}.f532-folder-content{padding:0 10px 12px}.f532-table-wrap{overflow:auto}.f532-table-wrap table{width:100%;min-width:650px;border-collapse:collapse;text-align:center}.f532-table-wrap th,.f532-table-wrap td{border:1px solid #d5e0da;padding:9px 6px}.f532-table-wrap th{background:#e6f1ed;color:#155444}.f532-plate{font-weight:700;white-space:nowrap;direction:rtl}.f532-empty{padding:20px;text-align:center;background:#fff;border:1px solid #d5e0da;border-radius:12px}';
 const st=document.createElement('style');st.id='f532LoadingFoldersCss';st.textContent=css;if(!document.getElementById(st.id))document.head.appendChild(st);
 const old=window.loadingReportsPage;
 if(typeof old==='function'&&!old.__fix532){
  const wrapped=function(){const out=old.apply(this,arguments);setTimeout(render,0);return out};
  wrapped.__fix532=true;window.loadingReportsPage=wrapped;
 }
 if(document.getElementById('f531Show'))setTimeout(render,0);
})();
"""
paths=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
if not all(p.is_file() for p in paths):raise SystemExit('FIX532 patches.js runtime mirrors missing')
for p in paths:
 s=p.read_text(encoding='utf-8')
 if 'FIX532: show loading report search results as driver folders' not in s:
  p.write_text(s.rstrip()+'\n\n'+JS.strip()+'\n',encoding='utf-8')
for name in ('app.js','patches.js','persist.js','index.html','style.css','sw.js'):
 ps=[ROOT/name,ROOT/'WEB_VERSION'/name,ROOT/'app/src/main/assets/www'/name]
 if all(x.is_file() for x in ps) and len({hashlib.sha256(x.read_bytes()).hexdigest() for x in ps})!=1:raise SystemExit('FIX532 runtime mirror mismatch: '+name)
print('FIX532 applied: report search now shows expandable driver folders, with loading rows only inside each folder; plate text is Persian and formatted ایران ۸۷ ۶۷۹ع۱۴.')
