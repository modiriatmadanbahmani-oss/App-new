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
/* FIX552: one stable leave checkbox handler; normalize Persian Jalali input before weekday calculation. */
(function fix552SingleStableLeaveHandler(){
 if(window.__FIX552__)return;window.__FIX552__=true;
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const ascii=s=>String(s??'')
  .replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d))
  .replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const names=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function parseDate(raw){
  const clean=ascii(raw).replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069\u00a0\u200c]/g,' ').trim();
  const m=clean.match(/(?:^|\D)(1[34]\d{2})\D+(\d{1,2})\D+(\d{1,2})(?:\D|$)/);
  if(!m)return null;
  const y=+m[1],mo=+m[2],d=+m[3];
  if(mo<1||mo>12||d<1||d>(mo<=6?31:mo<=11?30:30))return null;
  return {y,mo,d,text:fa(String(y)+'/'+String(mo).padStart(2,'0')+'/'+String(d).padStart(2,'0'))};
 }
 function weekdayOf(jy,jm,jd){
  let y=jy+1595;
  let days=-355668+365*y+Math.floor(y/33)*8+Math.floor((y%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor(--days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return gm<=12?names[new Date(gy,gm-1,gd,12).getDay()]:'';
 }
 function apply(){
  const details=document.getElementById('workDetails');
  const cb=document.getElementById('fix303Leave');
  if(!details||!cb?.checked)return;
  const date=details.querySelector('input[name="تاریخ"]');
  const field=details.querySelector('textarea[name="مرخصی"]');
  const display=document.getElementById('fix303LeaveDay');
  const parsed=parseDate(date?.value||date?.getAttribute('value')||'');
  if(date){
   date.type='text';date.setAttribute('dir','ltr');date.setAttribute('lang','fa');
   date.style.direction='ltr';date.style.textAlign='center';date.style.unicodeBidi='isolate';
   date.style.fontVariantNumeric='tabular-nums';
  }
  if(!parsed){
   if(display)display.textContent='تاریخ شمسی معتبر نیست؛ تاریخ را دوباره انتخاب کنید.';
   return;
  }
  // Normalize invisible RTL marks and separators once, keeping Persian digits visible.
  if(date&&date.value!==parsed.text)date.value=parsed.text;
  const day=weekdayOf(parsed.y,parsed.mo,parsed.d);
  if(!day){if(display)display.textContent='روز هفته از تاریخ انتخاب‌شده محاسبه نشد.';return}
  if(field){
   field.disabled=false;
   if(field.value!==day){field.value=day;field.dispatchEvent(new Event('input',{bubbles:true}));}
  }
  if(display)display.textContent='روز هفته: '+day;
 }
 function cleanLegacyCheckbox(){
  const cb=document.getElementById('fix303Leave');
  if(!cb||cb.dataset.fix552Cleaned)return;
  // Clone removes FIX303's onchange property and old FIX305/FIX306 target listeners.
  const clean=cb.cloneNode(true);
  clean.checked=cb.checked;
  clean.dataset.fix552Cleaned='1';
  clean.dataset.fix305='1';
  clean.dataset.fix548='1';
  clean.__fix306=true;
  clean.addEventListener('change',()=>setTimeout(apply,0));
  cb.replaceWith(clean);
  if(clean.checked)setTimeout(apply,0);
 }
 function install(){
  cleanLegacyCheckbox();
  const cb=document.getElementById('fix303Leave');
  if(cb?.checked)setTimeout(apply,0);
 }
 const view=document.getElementById('view');
 if(view&&!view.dataset.fix552Observer){
  view.dataset.fix552Observer='1';
  new MutationObserver(install).observe(view,{childList:true,subtree:true});
 }
 // Capture the checkbox before legacy handlers; do not allow competing handlers to flicker or overwrite it.
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){
   e.stopImmediatePropagation();
   setTimeout(apply,0);
  }else if(e.target?.matches?.('#workDetails input[name="تاریخ"]')){
   setTimeout(apply,0);
  }
 },true);
 window.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails input[name="تاریخ"]'))setTimeout(apply,0);
 },true);
 install();
 window.fix552ApplyDriverLeave=apply;
})();
"""
MARK="/* FIX552: one stable leave checkbox handler"
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if MARK not in s:s=s.rstrip()+"\n\n"+PATCH.strip()+"\n"
 p.write_text(s,encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX552: runtime patches.js mirrors differ")
print("FIX552 applied: one leave checkbox handler; selected Jalali date normalized and weekday derived from that date.")
