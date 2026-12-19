from pathlib import Path
ROOT=Path(".")
PATCH=r"""
/* FIX516: place selected-driver report action above history and print one complete ordered A4 report. */
(function fix516SelectedDriverHistoryPrint(){
 if(window.__FIX516_SELECTED_DRIVER_PRINT__)return;
 window.__FIX516_SELECTED_DRIVER_PRINT__=true;
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const latin=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const fmt=v=>{const n=Number(latin(v).replace(/[,٬]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?Math.round(n).toLocaleString('fa-IR'):String(v??'—')};
 const date=r=>r['تاریخ']||r['_date']||'—';
 const printable=(r)=>Object.entries(r||{}).filter(([k,v])=>!k.startsWith('_')&&v!==''&&v!==null&&v!==undefined&&!/امضاء روزانه راننده/.test(k));
 window.fix516PrintSelectedDriver=function(index){
  const g=(window._fix512DriverWorkFolders||[])[index];if(!g){window.appToast?.('پوشه راننده پیدا نشد');return}
  const records=Array.isArray(g.records)?g.records:[];
  if(!records.length){window.appToast?.('سابقه‌ای برای چاپ وجود ندارد');return}
  const body=records.map((r,i)=>{
   const cells=printable(r).map(([k,v])=>'<tr><th>'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('');
   const leave=Object.entries(r).filter(([k,v])=>/مرخصی/.test(k)&&v!==''&&v!==null&&v!==undefined).map(([k,v])=>'<tr class="leave"><th>'+esc(k)+'</th><td>'+esc(v)+'</td></tr>').join('');
   return '<section class="day"><h3>سابقه روز '+(i+1).toLocaleString('fa-IR')+' ـ '+esc(date(r))+'</h3><table>'+cells+leave+'</table></section>';
  }).join('');
  const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>گزارش کارکرد راننده</title><style>@page{size:A4 portrait;margin:12mm}*{box-sizing:border-box}body{font-family:Tahoma,Arial,sans-serif;direction:rtl;color:#202b31;font-size:9pt;line-height:1.55;margin:0}header{text-align:center;border-bottom:3px double #263f50;padding:0 0 9px;margin-bottom:12px}header h1{font-size:16pt;margin:0 0 3px}header div{font-size:10pt}h2{text-align:center;font-size:13pt;margin:10px 0 4px}.range{text-align:center;margin:5px 0 12px}.driver{text-align:center;font-weight:bold;margin:6px}.day{margin:0 0 10px;break-inside:avoid;page-break-inside:avoid}h3{font-size:10pt;background:#edf1f3;padding:6px;margin:8px 0 4px}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{border:1px solid #87939a;padding:5px;text-align:right;overflow-wrap:anywhere}th{width:32%;background:#f4f6f7}.leave th,.leave td{background:#fff5e7}.signatures{display:flex;justify-content:space-between;gap:25px;margin-top:24px;padding-top:14px;break-inside:avoid;page-break-inside:avoid}.signatures div{width:48%;text-align:center;border-top:1px solid #333;padding-top:8px}.no-break{break-inside:avoid}</style></head><body><header><h1>گروه صنعتی و معدنی گوهر زمین ایران</h1><div>سامانه مدیریت هوشمند معادن</div></header><h2>گزارش کارکرد راننده: '+esc(g.name)+'</h2><p class="range">از تاریخ: '+esc(date(records[0]))+'　 تا تاریخ: '+esc(date(records[records.length-1]))+'</p><p class="driver">تعداد سوابق: '+records.length.toLocaleString('fa-IR')+'</p>'+body+'<div class="signatures"><div>امضاء راننده</div><div>امضاء کارفرمایان</div></div></body></html>';
  if(window.MinePrint&&typeof window.MinePrint.printHtml==='function'){window.MinePrint.printHtml(html);return}
  const w=window.open('','_blank');if(!w){window.appToast?.('پنجره چاپ باز نشد؛ مجوز پنجره‌های بازشو را بررسی کنید.');return}
  w.document.open();w.document.write(html);w.document.close();setTimeout(()=>{w.focus();w.print()},500);
 };
 const old=window.openFolder;
 if(typeof old==='function'&&!old.__fix516){
  const wrapped=function(i){old.apply(this,arguments);const root=document.getElementById('view');const page=root?.querySelector('.driverWorkFoldersPage');if(!page)return;
   const toolbar=document.createElement('div');toolbar.className='fix516-report-toolbar';toolbar.style.cssText='margin:10px 0;display:flex;justify-content:flex-start';
   const b=document.createElement('button');b.type='button';b.textContent='گزارش و چاپ سوابق این راننده';b.onclick=()=>window.fix516PrintSelectedDriver(i);toolbar.appendChild(b);
   const heading=page.querySelector('h2');if(heading)heading.insertAdjacentElement('afterend',toolbar);else page.prepend(toolbar);
  };
  wrapped.__fix516=true;window.openFolder=wrapped;
 }
 // FIX512 keeps openFolder private inside its closure, so attach to the actual folder button path as well.
 document.addEventListener('click',function(e){
  const b=e.target?.closest?.('.fix512OpenFolder');if(!b)return;
  const i=Number(b.dataset.folderIndex);
  setTimeout(()=>{
   const page=document.querySelector('#view .driverWorkFoldersPage');if(!page||page.querySelector('.fix516-report-toolbar'))return;
   const toolbar=document.createElement('div');toolbar.className='fix516-report-toolbar';toolbar.style.cssText='margin:10px 0;display:flex;justify-content:flex-start';
   const p=document.createElement('button');p.type='button';p.textContent='گزارش و چاپ سوابق این راننده';p.onclick=()=>window.fix516PrintSelectedDriver(i);toolbar.appendChild(p);
   const h=page.querySelector('h2');if(h)h.insertAdjacentElement('afterend',toolbar);else page.prepend(toolbar);
  },0);
 },true);
})();
"""
paths=[ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]
for p in paths:
 if not p.is_file():raise SystemExit("FIX516 missing runtime "+str(p))
 s=p.read_text(encoding="utf-8")
 if "FIX516: place selected-driver report action" not in s:s+="\n"+PATCH+"\n"
 p.write_text(s,encoding="utf-8")
if len({p.read_bytes() for p in paths})!=1:raise SystemExit("FIX516 runtime mirrors differ")
print("FIX516 selected driver report action and single-report print layout applied.")
