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
/* FIX552: one stable leave checkbox handler; normalize actual driver date and populate leave/description. */
(function fix552SingleStableLeaveHandler(){
 if(window.__FIX552__)return;window.__FIX552__=true;
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const names=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function parse(raw){
  let s=en(raw).replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069\u00a0\u200c]/g,'').trim();
  let m=s.match(/(1[34]\d{2})\D{0,8}(\d{1,2})\D{0,8}(\d{1,2})/);
  if(!m){
   const digits=s.replace(/\D/g,'');
   if(/^(1[34]\d{6})$/.test(digits))m=[digits,digits.slice(0,4),String(+digits.slice(4,6)),String(+digits.slice(6,8))];
  }
  if(!m&&/^\d{4}-\d{2}-\d{2}$/.test(s)){
   const a=s.split('-').map(Number),dt=new Date(a[0],a[1]-1,a[2],12);
   if(Number.isFinite(dt.getTime())){
    const p=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Tehran',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(dt);
    const get=t=>p.find(x=>x.type===t)?.value;
    m=[s,get('year'),get('month'),get('day')];
   }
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
 const box=()=>document.getElementById('workDetails');
 function dateField(root){
  return root?.querySelector('input[name="تاریخ"],input[name*="تاریخ"]')||
   [...(root?.querySelectorAll('input')||[])].find(x=>parse(x.value||x.getAttribute('value')||''));
 }
 function apply(){
  const root=box(),cb=document.getElementById('fix303Leave');
  if(!root||!cb?.checked)return '';
  const date=dateField(root),display=document.getElementById('fix303LeaveDay');
  if(!date){if(display)display.textContent='فیلد تاریخ پیدا نشد؛ تاریخ را دوباره انتخاب کنید.';return ''}
  const parsed=parse(date.value||date.getAttribute('value')||'');
  date.type='text';date.setAttribute('dir','ltr');date.setAttribute('lang','fa');
  date.style.direction='ltr';date.style.textAlign='center';date.style.unicodeBidi='isolate';
  date.style.fontVariantNumeric='tabular-nums';date.style.letterSpacing='normal';
  if(!parsed){if(display)display.textContent='تاریخ شمسی معتبر نیست؛ تاریخ را دوباره انتخاب کنید.';return ''}
  date.value=parsed.text;
  const day=weekday(parsed.y,parsed.mo,parsed.d);
  if(!day){if(display)display.textContent='روز هفته از تاریخ انتخاب‌شده محاسبه نشد.';return ''}
  for(const field of root.querySelectorAll('[name="مرخصی"],[name="توضیحات"]')){
   if(field.matches('input,textarea')){field.disabled=false;field.value=day;field.dispatchEvent(new Event('input',{bubbles:true}));}
  }
  if(display)display.textContent='روز هفته: '+day;
  return day;
 }
 function clean(){
  const cb=document.getElementById('fix303Leave');
  if(cb&&!cb.dataset.fix552Cleaned){
   const clone=cb.cloneNode(true);clone.checked=cb.checked;clone.dataset.fix552Cleaned='1';
   clone.dataset.fix305='1';clone.dataset.fix548='1';clone.__fix306=true;cb.replaceWith(clone);
  }
  if(document.getElementById('fix303Leave')?.checked)apply();
 }
 const view=document.getElementById('view');
 if(view&&!view.dataset.fix552Observer){view.dataset.fix552Observer='1';new MutationObserver(clean).observe(view,{childList:true,subtree:true});}
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){e.stopImmediatePropagation();setTimeout(apply,0);}
  else if(e.target?.closest?.('#workDetails')&&e.target?.matches?.('input[name="تاریخ"],input[name*="تاریخ"]'))setTimeout(apply,0);
 },true);
 window.addEventListener('input',e=>{
  if(e.target?.closest?.('#workDetails')&&e.target?.matches?.('input[name="تاریخ"],input[name*="تاریخ"]'))setTimeout(apply,0);
 },true);
 clean();
 const priorSave=window.fix544SaveLeave;
 if(typeof priorSave==='function'&&!priorSave.__fix552){
  const wrapped=async function(form){apply();return priorSave.apply(this,arguments);};
  wrapped.__fix552=true;window.fix544SaveLeave=wrapped;
 }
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
