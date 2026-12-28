from pathlib import Path
import hashlib

TARGETS=[
 Path("patches.js"),
 Path("WEB_VERSION/patches.js"),
 Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
 raise SystemExit("FIX552: runtime patches.js mirror missing")

PATCH=r"""
/* FIX552: resolve the real driver work form, fill its leave/description field, and preserve leave rows for print. */
(function fix552ActualLeaveField(){
 if(window.__FIX552_ACTUAL_FIELD__)return;window.__FIX552_ACTUAL_FIELD__=true;
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const names=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 const roots=()=>['workDetails','workForm'].map(id=>document.getElementById(id)).filter(Boolean);
 function parseDate(raw){
  let s=en(raw).replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069\u00a0\u200c]/g,'').trim();
  let m=s.match(/(1[34]\d{2})[^\d]{0,12}(\d{1,2})[^\d]{0,12}(\d{1,2})/);
  if(!m){
   const compact=s.replace(/\D/g,'');
   if(/^1[34]\d{6}$/.test(compact))m=[compact,compact.slice(0,4),compact.slice(4,6),compact.slice(6,8)];
  }
  if(!m&&/^20\d{2}-\d{2}-\d{2}$/.test(s)){
   const [gy,gm,gd]=s.split('-').map(Number);
   const dt=new Date(Date.UTC(gy,gm-1,gd,12));
   const parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(dt);
   const get=k=>parts.find(x=>x.type===k)?.value;
   m=[s,get('year'),get('month'),get('day')];
  }
  if(!m)return null;
  const y=+m[1],mo=+m[2],d=+m[3];
  if(y<1300||y>1499||mo<1||mo>12||d<1||d>(mo<=6?31:mo<=11?30:30))return null;
  return {y,mo,d,text:fa(String(y)+'/'+String(mo).padStart(2,'0')+'/'+String(d).padStart(2,'0'))};
 }
 function weekday(jy,jm,jd){
  let y=jy+1595,days=-355668+365*y+Math.floor(y/33)*8+Math.floor((y%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor(--days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return gm<=12?names[new Date(gy,gm-1,gd,12).getDay()]:'';
 }
 function findDate(){
  for(const root of roots()){
   const found=root.querySelector('input[name="تاریخ"],input[name*="تاریخ"]');
   if(found)return found;
  }
  return null;
 }
 function findLeaveFields(){
  const found=[];
  for(const root of roots()){
   root.querySelectorAll('textarea,input:not([type="checkbox"]):not([type="file"])').forEach(el=>{
    const key=[el.name,el.id,el.getAttribute('aria-label'),el.placeholder,el.parentElement?.innerText,el.previousElementSibling?.innerText].join(' ');
    if(/مرخصی|توضیحات/.test(key)&&!found.includes(el))found.push(el);
   });
  }
  return found;
 }
 function apply(){
  const cb=document.getElementById('fix303Leave');
  if(!cb?.checked)return '';
  const date=findDate(),fields=findLeaveFields();
  if(!date)return '';
  const parsed=parseDate(date.value||date.getAttribute('value')||'');
  date.setAttribute('dir','ltr');date.setAttribute('lang','fa');
  date.style.direction='ltr';date.style.textAlign='center';date.style.unicodeBidi='isolate';
  date.style.fontVariantNumeric='tabular-nums';date.style.letterSpacing='normal';
  if(!parsed)return '';
  date.value=parsed.text;
  const day=weekday(parsed.y,parsed.mo,parsed.d);
  if(!day)return '';
  fields.forEach(field=>{
   field.disabled=false;
   if(field.value!==day){
    field.value=day;
    field.dataset.fix552AutoWeekday=day;
    field.dispatchEvent(new Event('input',{bubbles:true}));
   }
  });
  const display=document.getElementById('fix303LeaveDay');
  if(display)display.textContent='روز هفته: '+day;
  return day;
 }
 function install(){
  if(document.getElementById('fix303Leave')?.checked)apply();
 }
 // Capture the checkbox before any legacy handlers can toggle the date/description repeatedly.
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){
   e.stopImmediatePropagation();
   setTimeout(apply,0);
  }else if(e.target?.matches?.('#workDetails input[name*="تاریخ"],#workForm input[name*="تاریخ"]')){
   setTimeout(apply,0);
  }
 },true);
 window.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails input[name*="تاریخ"],#workForm input[name*="تاریخ"]'))setTimeout(apply,0);
 },true);
 const view=document.getElementById('view');
 if(view&&!view.dataset.fix552ActualObserver){
  view.dataset.fix552ActualObserver='1';
  new MutationObserver(install).observe(view,{childList:true,subtree:true});
 }
 install();
 // FIX548's established save routine writes a leave record with status, date and weekday.
 // Normalize the actual form date and fill the real textarea before delegating to that routine.
 const priorSave=window.fix544SaveLeave;
 if(typeof priorSave==='function'&&!priorSave.__fix552Actual){
  const wrapped=async function(form){
   const day=apply();
   if(!day)throw new Error('تاریخ شمسی را انتخاب کنید تا روز هفته در توضیحات درج شود.');
   return priorSave.apply(this,arguments);
  };
  wrapped.__fix552Actual=true;
  window.fix544SaveLeave=wrapped;
 }
 window.fix552ApplyDriverLeave=apply;
})();
"""
MARK="/* FIX552: resolve the real driver work form"
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if MARK in s:s=s[:s.index(MARK)].rstrip()+"\n"
 else:
  old="/* FIX552: one stable leave checkbox handler"
  if old in s:s=s[:s.index(old)].rstrip()+"\n"
 s=s.rstrip()+"\n\n"+PATCH.strip()+"\n"
 p.write_text(s,encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX552: runtime patches.js mirrors differ")
print("FIX552 applied: actual workDetails/workForm field resolution, selected Jalali weekday in leave/description, and leave-record save delegation.")
