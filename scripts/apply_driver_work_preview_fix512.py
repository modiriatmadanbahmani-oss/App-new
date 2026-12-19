from pathlib import Path
# FIX512 workflow-trigger revision: run after the FIX512 step was added to the release workflow.
import re

ROOT = Path(".")
java = ROOT / "app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file() or "captureElementJpg(" not in java.read_text(encoding="utf-8"):
    raise SystemExit("FIX512 requires the existing Android exact-WebView preview capture bridge from FIX500.")

runtime = ROOT / "app/src/main/assets/www/patches.js"
if not runtime.is_file():
    raise SystemExit("FIX512: Android patches.js missing")
s = runtime.read_text(encoding="utf-8")

# Replace the old hand-redrawn canvas export. The JPG must be a capture of the
# exact preview DOM element currently visible to the user.
start = s.find(" async function saveJpg(){")
if start < 0:
    start = s.find(" function saveJpg(){")
end = s.find(" function finalSave(){", start)
if start < 0 or end < 0:
    raise SystemExit("FIX512: driver preview JPG function boundaries not found")
new_save = r"""
 async function saveJpg(){
  const preview=document.getElementById('fix510Preview');
  const r=pending;
  if(!r||!preview){toast('پیش‌نمایش فعلی برای ذخیره عکس پیدا نشد');return}
  const button=document.getElementById('fix510Jpg');
  if(button){button.disabled=true;button.textContent='در حال ذخیره عکس همین پیش‌نمایش…'}
  try{
   if(!window.MinePrint||typeof window.MinePrint.captureElementJpg!=='function')
    throw new Error('ارتباط عکس‌برداری مستقیم از پیش‌نمایش با گالری اندروید برقرار نیست');
   preview.scrollIntoView({block:'start',behavior:'instant'});
   await new Promise(resolve=>setTimeout(resolve,180));
   const rect=preview.getBoundingClientRect();
   if(rect.width<=0||rect.height<=0)throw new Error('کادر پیش‌نمایش قابل مشاهده نیست');
   const requestId='driver-work-preview-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
   const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
   const saved=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('پاسخ ذخیره عکس از گوشی دریافت نشد'))},45000);
    waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];ok?resolve(true):reject(new Error('ذخیره عکس پیش‌نمایش ناموفق بود'))};
    try{
     const filename='کارکرد-'+String(r['نام راننده']||'راننده').replace(/[\\/:*?"<>|]/g,'-')+'-'+Date.now()+'.jpg';
     window.MinePrint.captureElementJpg(rect.left,rect.top,rect.width,rect.height,filename,requestId);
    }catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
   });
   if(!saved)throw new Error('گالری ذخیره عکس را تأیید نکرد');
   toast('عکس دقیقاً از همین پیش‌نمایش در گالری ذخیره شد');
  }catch(e){console.error('FIX512 exact driver preview JPG',e);toast('ذخیره عکس ناموفق بود: '+(e.message||'خطای نامشخص'))}
  finally{if(button){button.disabled=false;button.textContent='ذخیره عکس JPG'}}
 }
"""
s = s[:start] + new_save + s[end:]

report = r"""
/* FIX512: driver-by-driver folders with expandable full daily work details. */
(function fix512DriverWorkFolders(){
 if(window.__FIX512_DRIVER_WORK_FOLDERS__)return;
 window.__FIX512_DRIVER_WORK_FOLDERS__=true;
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const digits=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const nameOf=r=>String(r['نام راننده']||r['نام و نام خانوادگی راننده']||r['نام کامل راننده']||'بدون نام').replace(/\s+/g,' ').trim();
 const dateOf=r=>String(r['تاریخ']||r._date||'بدون تاریخ');
 const dateKey=v=>{
  const z=digits(v).replace(/[.\-]/g,'/');
  const m=z.match(/(1[34]\d{2})\/(\d{1,2})\/(\d{1,2})/);
  if(m)return m[1]+String(+m[2]).padStart(2,'0')+String(+m[3]).padStart(2,'0');
  return typeof window.driverCalendarJalaliKey==='function'?String(window.driverCalendarJalaliKey(z)||''):'';
 };
 const money=v=>{const n=Number(digits(v).replace(/[,٬]/g,'').replace(/[^0-9.-]/g,''));return Number.isFinite(n)?n:0};
 const fmt=v=>Math.round(Number(v)||0).toLocaleString('fa-IR');
 const read=()=>{try{const a=window.load('records:کارکرد راننده‌ها');return Array.isArray(a)?a:[]}catch(e){return []}};
 const fields=r=>Object.entries(r||{}).filter(([k,v])=>!k.startsWith('_')&&v!==''&&v!==null&&v!==undefined&&!k.includes('اعمال شود'));
 function pageShell(){
  const root=document.getElementById('view');if(!root)return;
  const drivers=typeof window.sharedDriverDirectory==='function'?window.sharedDriverDirectory():[];
  root.innerHTML='<div class="page driverWorkFoldersPage"><button class="back" type="button" onclick="driverWorkPage()">بازگشت</button><h2>گزارش دوره‌ای کارکرد راننده‌ها</h2><label>از تاریخ شمسی</label><input id="dwReportFrom" type="date"><label>تا تاریخ شمسی</label><input id="dwReportTo" type="date"><label>انتخاب راننده</label><select id="dwReportDriver"><option value="">همه رانندگان</option>'+drivers.map(d=>'<option value="'+esc(d.name)+'">'+esc(d.name)+'</option>').join('')+'</select><button type="button" id="fix512BuildFolders">نمایش پوشه راننده‌ها</button><div id="fix512FolderList" class="list"></div></div>';
  const b=document.getElementById('fix512BuildFolders');if(b)b.onclick=build;
  build();
 }
 function build(){
  const all=read(),from=dateKey(document.getElementById('dwReportFrom')?.value||''),to=dateKey(document.getElementById('dwReportTo')?.value||''),selected=String(document.getElementById('dwReportDriver')?.value||'').trim();
  if(from&&to&&from>to){window.appToast?.('تاریخ شروع نباید بعد از تاریخ پایان باشد');return}
  const grouped=new Map();
  for(const r of all){
   const name=nameOf(r),d=dateKey(dateOf(r));
   if(selected&&name!==selected)continue;
   if(from&&d&&d<from)continue;
   if(to&&d&&d>to)continue;
   const key=name.toLocaleLowerCase('fa-IR');
   if(!grouped.has(key))grouped.set(key,{name,records:[],total:0});
   const g=grouped.get(key);g.records.push(r);g.total+=money(r['مبلغ کارکرد برآوردی']);
  }
  const folders=[...grouped.values()].sort((a,b)=>a.name.localeCompare(b.name,'fa'));
  window._fix512DriverWorkFolders=folders;
  const host=document.getElementById('fix512FolderList');if(!host)return;
  host.innerHTML=folders.map((g,i)=>'<div class="record fix512-driver-folder" style="border:1px solid #c5cdd1;border-radius:10px;padding:12px;margin:9px 0"><div style="font-size:18px;font-weight:bold">📁 '+esc(g.name)+'</div><p>تعداد روزهای ثبت‌شده: '+fmt(g.records.length)+' | جمع مبلغ کارکرد: '+fmt(g.total)+' تومان</p><button type="button" data-folder-index="'+i+'" class="fix512OpenFolder">باز کردن پوشه راننده</button></div>').join('')||'<p>برای این بازه کارکردی ثبت نشده است.</p>';
  host.querySelectorAll('.fix512OpenFolder').forEach(b=>b.onclick=()=>openFolder(Number(b.dataset.folderIndex)));
 }
 function openFolder(i){
  const g=(window._fix512DriverWorkFolders||[])[i];if(!g)return;
  const root=document.getElementById('view');if(!root)return;
  const rows=g.records.slice().sort((a,b)=>dateKey(dateOf(b)).localeCompare(dateKey(dateOf(a))));
  root.innerHTML='<div class="page driverWorkFoldersPage"><button class="back" type="button" id="fix512BackFolders">بازگشت به پوشه راننده‌ها</button><h2>📁 '+esc(g.name)+'</h2><p>ریز کارکردهای روزانه این راننده</p><div class="list">'+rows.map((r,j)=>{
   const vals=fields(r).filter(([k])=>k!=='امضاء روزانه راننده');
   const sig=r['امضاء روزانه راننده'];
   return '<details class="record" style="border:1px solid #c5cdd1;border-radius:9px;padding:10px;margin:8px 0"><summary style="font-weight:bold;cursor:pointer">'+esc(dateOf(r))+' — '+esc(r['کارکرد خالص']||'')+' — '+fmt(money(r['مبلغ کارکرد برآوردی']))+' تومان</summary><div style="margin-top:10px;display:grid;grid-template-columns:1fr;gap:6px">'+vals.map(([k,v])=>'<div style="padding:6px;border-bottom:1px solid #e0e0e0"><b>'+esc(k)+':</b> '+esc(v)+'</div>').join('')+(sig?'<div><b>امضای روزانه راننده:</b><br><img alt="امضای راننده" src="'+esc(sig)+'" style="max-width:100%;max-height:120px;object-fit:contain;background:white"></div>':'')+'</div></details>';
  }).join('')+'</div></div>';
  document.getElementById('fix512BackFolders').onclick=pageShell;
 }
 window.driverWorkReportsPage=pageShell;
 window.buildDriverReport=build;
})();
"""
if "FIX512: driver-by-driver folders" not in s:
    s += "\n" + report + "\n"

# Cache-bust all runtime mirrors; the workflow validates they remain identical.
for p in [ROOT/"persist.js", ROOT/"WEB_VERSION/persist.js", ROOT/"app/src/main/assets/www/persist.js"]:
    if p.is_file():
        t=p.read_text(encoding="utf-8")
        t=t.replace("app.js?v=511","app.js?v=512").replace("patches.js?v=511","patches.js?v=512")
        p.write_text(t,encoding="utf-8")
for p in [ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]:
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf-8")
print("FIX512 applied: exact currently displayed driver preview capture + separate per-driver folders with expandable daily details.")
