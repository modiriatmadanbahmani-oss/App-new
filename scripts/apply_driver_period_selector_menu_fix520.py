from pathlib import Path
import hashlib

ROOT=Path("."); A=ROOT/"app/src/main/assets/www"; P=A/"patches.js"
if not P.is_file(): raise SystemExit("FIX520: Android patches.js missing")
p=P.read_text(encoding="utf-8")
PATCH=r"""
/* FIX520: populate periodic driver selector from saved machine contracts and remove obsolete daily/monthly report menu option. */
(function fix520DriverDirectoryAndMenu(){
 if(window.__FIX520__)return;window.__FIX520__=true;
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
 const read=k=>{try{const v=window.load?.('records:'+k);return Array.isArray(v)?v:[]}catch(e){return []}};
 const machineList=()=>{
  try{if(Array.isArray(window.machineTypes))return window.machineTypes}catch(e){}
  try{if(typeof machineTypes!=='undefined'&&Array.isArray(machineTypes))return machineTypes}catch(e){}
  return [];
 };
 const driverName=r=>{
  if(!r||typeof r!=='object')return '';
  let n=r['نام و نام خانوادگی راننده']||r['نام کامل راننده']||r['نام راننده']||r['راننده']||r['نام و نام خانوادگی']||'';
  if(!n){const first=r['نام']||r['نام راننده']||'',last=r['نام خانوادگی']||r['نام خانوادگی راننده']||r['نام راننده خانوادگی']||'';n=[first,last].filter(Boolean).join(' ')}
  return clean(n);
 };
 function registeredDrivers(){
  const map=new Map();
  const add=(name,meta={})=>{
   name=clean(name);if(!name||name==='بدون نام')return;
   const key=name.toLocaleLowerCase('fa-IR');
   if(!map.has(key))map.set(key,{name,machine:meta.machine||'',nid:meta.nid||''});
   else {const d=map.get(key);if(!d.machine&&meta.machine)d.machine=meta.machine;if(!d.nid&&meta.nid)d.nid=meta.nid}
  };
  // Preserve the application's canonical shared directory when it contains entries.
  try{
   if(typeof window.sharedDriverDirectory==='function'){
    const rows=window.sharedDriverDirectory();
    if(Array.isArray(rows))rows.forEach(d=>add(d?.name||driverName(d),{machine:d?.machine||'',nid:d?.nid||d?.nationalId||''}));
   }
  }catch(e){console.warn('FIX520 shared driver directory',e)}
  // Registered equipment drivers are stored in the contract records for each machine type.
  for(const type of machineList()){
   for(const r of read(type)){
    const name=driverName(r);
    if(name)add(name,{machine:type,nid:r['کد ملی راننده']||r['کد ملی']||r['شماره ملی']||''});
   }
  }
  // Also include drivers already present in daily work history, even if a contract lookup is unavailable.
  for(const r of read('کارکرد راننده‌ها'))add(driverName(r));
  return [...map.values()].sort((a,b)=>a.name.localeCompare(b.name,'fa'));
 }
 window.fix520RegisteredDriverDirectory=registeredDrivers;
 function fillReportDriverSelect(){
  const select=document.getElementById('dwReportDriver');if(!select)return;
  const previous=clean(select.value);
  const drivers=registeredDrivers();
  const options=['<option value="">همه رانندگان</option>',...drivers.map(d=>'<option value="'+String(d.name).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))+'">'+String(d.name).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))+'</option>')];
  const html=options.join('');
  if(select.dataset.fix520Options===html)return;
  select.dataset.fix520Options=html;
  select.innerHTML=html;
  if(previous&&drivers.some(d=>d.name===previous))select.value=previous;
  select.dataset.fix520Count=String(drivers.length);
  const label=select.closest('.page')?.querySelector('label[for="'+select.id+'"]');
  if(!drivers.length){
   const note=document.getElementById('fix520DriverDirectoryNote')||document.createElement('p');
   note.id='fix520DriverDirectoryNote';note.textContent='راننده ثبت‌شده‌ای در اطلاعات ماشین‌آلات پیدا نشد؛ ابتدا ثبت راننده و قرارداد ماشین‌آلات را بررسی کنید.';
   note.style.cssText='color:#9a4b20;font-size:13px;margin:8px 0';
   select.insertAdjacentElement('afterend',note);
  }else document.getElementById('fix520DriverDirectoryNote')?.remove();
 }
 const oldReportPage=window.driverWorkReportsPage;
 if(typeof oldReportPage==='function'&&!oldReportPage.__fix520){
  const wrapped=function(){
   const result=oldReportPage.apply(this,arguments);
   setTimeout(fillReportDriverSelect,0);
   return result;
  };
  wrapped.__fix520=true;window.driverWorkReportsPage=wrapped;
 }
 // If the report page is already open, repair the selector without requiring navigation.
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fillReportDriverSelect,{once:true});
 setTimeout(fillReportDriverSelect,0);
 // Remove only the obsolete item from the "ثبت کارکرد راننده‌ها" landing page.
 function removeObsoleteReportOption(){
  const root=document.getElementById('view');if(!root)return;
  const page=root.querySelector('.driverWorkPage')||root.querySelector('.page');
  if(!page)return;
  const heading=clean(page.querySelector('h2')?.textContent||'');
  if(!/ثبت کارکرد راننده.?ها/.test(heading)&&!page.classList.contains('driverWorkPage'))return;
  const candidates=[...page.querySelectorAll('button,a,[role="button"],.tile,.menu-item,.card,.list>div')];
  for(const el of candidates){
   if(el.dataset.fix520Removed==='1')continue;
   const label=clean(el.innerText||el.textContent||'');
   if(/^گزارش\s*روزانه\s*[\/／]\s*ماهانه\s*کارکرد(?:\s*راننده.?ها)?$/.test(label)||
      /^گزارش\s*روزانه\s*\/\s*ماهانه\s*کارکرد/.test(label)){
    const target=el.closest('.tile,.menu-item,.card')||el;
    target.remove();continue;
   }
  }
 }
 const oldDriverPage=window.driverWorkPage;
 if(typeof oldDriverPage==='function'&&!oldDriverPage.__fix520){
  const wrapped=function(){
   const result=oldDriverPage.apply(this,arguments);
   setTimeout(removeObsoleteReportOption,0);
   return result;
  };
  wrapped.__fix520=true;window.driverWorkPage=wrapped;
 }
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix520Observer){
  root.dataset.fix520Observer='1';
  new MutationObserver(()=>{removeObsoleteReportOption();if(document.getElementById('dwReportDriver'))fillReportDriverSelect()})
   .observe(root,{childList:true,subtree:true});
 }
})();
"""
if "FIX520: populate periodic driver selector" not in p:p += "\n"+PATCH+"\n"
P.write_text(p,encoding="utf-8")
for dest in (ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js"):dest.write_bytes(P.read_bytes())
for n in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 copies=[ROOT/n,ROOT/"WEB_VERSION"/n,A/n]
 if any(not x.is_file() for x in copies):raise SystemExit("FIX520 missing runtime mirror: "+n)
 if len({hashlib.sha256(x.read_bytes()).hexdigest() for x in copies})!=1:raise SystemExit("FIX520 runtime mirrors differ: "+n)
for token in ("FIX520: populate periodic driver selector","window.fix520RegisteredDriverDirectory=registeredDrivers","function removeObsoleteReportOption","window.driverWorkReportsPage=wrapped","window.driverWorkPage=wrapped"):
 if token not in p:raise SystemExit("FIX520 audit failed: "+token)
print("FIX520 OK: driver selector uses shared directory + each machine's saved driver contracts + work history; obsolete daily/monthly report option removed only from driver-work landing page; runtime mirrors identical.")
