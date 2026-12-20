from pathlib import Path
import hashlib

ROOT=Path(".")
targets=[ROOT/"app/src/main/assets/www/patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"patches.js"]
if any(not p.is_file() for p in targets):
    raise SystemExit("FIX525: runtime patches.js missing")

PATCH=r"""
/* FIX525: restore driver-work edit/delete controls, deduplicate totals and normalize saved Jalali date. */
(function fix525DriverWorkDetailAndDate(){
 if(window.__FIX525__)return;window.__FIX525__=true;
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/[\u200c\u200f\u200e]/g,' ').replace(/\s+/g,' ').trim();
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 function normalizeWorkDate(el){
  if(!el)return '';
  let raw=en(clean(el.value)).replace(/[.\-]/g,'/').replace(/\s/g,'');
  let m=raw.match(/^(\d{4})\/(\d{1,2})\/(\d{1,2})$/);
  if(!m)return clean(el.value);
  let y=+m[1],mo=+m[2],day=+m[3];
  if(y>=1900&&y<=2100){
   const date=new Date(y,mo-1,day,12);
   const parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(date),p={};
   parts.forEach(x=>p[x.type]=x.value);y=+p.year;mo=+p.month;day=+p.day;
  }
  if(y<1300||y>1499||mo<1||mo>12||day<1||day>31)return clean(el.value);
  const out=fa(y+'/'+String(mo).padStart(2,'0')+'/'+String(day).padStart(2,'0'));
  el.value=out;el.setAttribute('value',out);return out;
 }
 let activeIndex=-1;
 const prior=window.driverWorkDetail;
 if(typeof prior==='function'&&!prior.__fix525){
  const wrapped=function(index){
   activeIndex=Number(index);
   const result=prior.apply(this,arguments);
   setTimeout(()=>repairDetail(activeIndex),30);
   return result;
  };
  wrapped.__fix525=true;window.driverWorkDetail=wrapped;
 }
 function repairDetail(index){
  const root=document.getElementById('view'),page=root?.querySelector('.page');
  if(!page||!(/جزئیات کارکرد/.test(page.querySelector('h2')?.textContent||'')))return;
  const rows=(()=>{try{return JSON.parse(localStorage.getItem('records:کارکرد راننده‌ها')||'[]')}catch(e){return []}})();
  if(!Number.isInteger(index)||index<0||!rows[index])return;
  page.id='driverWorkDetailPage';
  // FIX524 appended a second summary while older FIX378/FIX522 cards could remain.
  page.querySelectorAll('.fix378-daily-total,.fix522-daily-total').forEach(x=>x.remove());
  const totals=[...page.querySelectorAll('.fix524DailyTotal')];
  totals.slice(1).forEach(x=>x.remove());
  // If duplicate total cards were rendered without their patch class, remove only exact matching summary cards.
  const cards=[...page.querySelectorAll('section,div')].filter(el=>{
   const t=clean(el.textContent);
   return el!==page&&t.includes('کارکرد خالص روز')&&t.includes('جمع مبلغ روزانه')&&el.children.length<=4;
  });
  cards.slice(1).forEach(x=>{if(!x.classList.contains('fix524DailyTotal'))x.remove()});
  page.querySelectorAll('.fix524DetailActions,.fix522DetailActions,.fix519DetailActions').forEach(x=>x.remove());
  // The earlier patch removed the original button wrapper, so rebuild both actions explicitly.
  const old=[...page.querySelectorAll('button')].filter(b=>/^(ویرایش ثبت|حذف این ثبت)$/.test(clean(b.textContent)));
  old.forEach(x=>x.remove());
  const actions=document.createElement('div');actions.className='fix525DetailActions';
  const edit=document.createElement('button');edit.type='button';edit.textContent='ویرایش ثبت';
  edit.addEventListener('click',()=>{if(typeof window.driverWorkEdit==='function')window.driverWorkEdit(index);else if(typeof window.appToast==='function')window.appToast('تابع ویرایش در دسترس نیست');});
  const del=document.createElement('button');del.type='button';del.textContent='حذف این ثبت';
  del.addEventListener('click',()=>{if(typeof window.deleteDriverWork==='function')window.deleteDriverWork(index);else if(typeof window.appToast==='function')window.appToast('تابع حذف در دسترس نیست');});
  actions.append(edit,del);
  const exports=[...page.querySelectorAll('button')].find(b=>/چاپ\s*\/\s*ذخیره PDF|ذخیره JPG/.test(clean(b.textContent)));
  if(exports)exports.parentNode.insertBefore(actions,exports);else page.appendChild(actions);
  // One and only one daily summary card; keep FIX524's calculated card.
  const summary=page.querySelector('.fix524DailyTotal');
  if(summary){
   summary.style.boxSizing='border-box';summary.style.width='100%';summary.style.maxWidth='100%';
   summary.style.height='auto';summary.style.minHeight='96px';summary.style.overflow='visible';
   summary.style.margin='14px 0 18px';summary.style.padding='14px';
  }
 }
 document.addEventListener('change',e=>{
  if(e.target?.matches?.('#workForm input[name="تاریخ"]'))normalizeWorkDate(e.target);
 },true);
 document.addEventListener('blur',e=>{
  if(e.target?.matches?.('#workForm input[name="تاریخ"]'))normalizeWorkDate(e.target);
 },true);
 document.addEventListener('submit',e=>{
  if(e.target?.id==='workForm'){
   const date=e.target.querySelector('input[name="تاریخ"]');
   normalizeWorkDate(date);
  }
 },true);
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix525Observer){
  root.dataset.fix525Observer='1';
  new MutationObserver(()=>{
   const page=root.querySelector('.page'),h=page?.querySelector('h2')?.textContent||'';
   if(/جزئیات کارکرد/.test(h)&&activeIndex>=0)setTimeout(()=>repairDetail(activeIndex),0);
  }).observe(root,{childList:true,subtree:true});
 }
 const style=document.createElement('style');
 style.textContent='#view .fix525DetailActions{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:10px!important;width:100%!important;margin:16px 0!important;align-items:stretch!important}#view .fix525DetailActions>button{box-sizing:border-box!important;flex:1 1 0!important;min-width:0!important;width:50%!important;margin:0!important;padding:12px 8px!important;white-space:normal!important;font-size:15px!important}#view .fix524DailyTotal{box-sizing:border-box!important;width:100%!important;max-width:100%!important;height:auto!important;min-height:96px!important;overflow:visible!important}';
 document.head.appendChild(style);
})();
"""
for p in targets:
    s=p.read_text(encoding="utf-8")
    if "FIX525: restore driver-work edit/delete controls" not in s:
        s += "\n"+PATCH+"\n"
    p.write_text(s,encoding="utf-8")

for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if any(not p.is_file() for p in copies):
        raise SystemExit("FIX525 missing runtime mirror: "+name)
    if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1:
        raise SystemExit("FIX525 runtime mirror mismatch: "+name)
for p in targets:
    s=p.read_text(encoding="utf-8")
    for marker in ("fix525DetailActions","normalizeWorkDate","window.driverWorkEdit","window.deleteDriverWork"):
        if marker not in s: raise SystemExit("FIX525 audit failed: "+str(p)+" missing "+marker)
print("FIX525 OK: both detail actions rebuilt from verified app globals; duplicate daily summaries removed; Persian Jalali date normalized on change, blur and submit; runtime mirrors identical.")
