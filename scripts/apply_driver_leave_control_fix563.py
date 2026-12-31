from pathlib import Path
import hashlib

TARGETS=[Path('patches.js'),Path('WEB_VERSION/patches.js'),Path('app/src/main/assets/www/patches.js')]
for p in TARGETS:
    if not p.is_file(): raise SystemExit(f'FIX563: missing runtime file {p}')
MARKER='/* FIX563: install the leave checkbox in the actual active driver form. */'
PATCH=r'''
/* FIX563: install the leave checkbox in the actual active driver form. */
(function fix563ActiveDriverLeaveControl(){
 if(window.__FIX563_ACTIVE_LEAVE_CONTROL__)return;
 window.__FIX563_ACTIVE_LEAVE_CONTROL__=true;
 const weekdays=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 const ascii=s=>String(s??'').replace(/[۰-۹]/g,c=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(c))).replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c)));
 function weekday(value){
  const parts=ascii(value).trim().replace(/[٫.-]/g,'/').split('/');
  if(parts.length!==3)return '';
  const jy=Number(parts[0]),jm=Number(parts[1]),jd=Number(parts[2]);
  if(!Number.isInteger(jy)||jy<1300||jy>1499||jm<1||jm>12||jd<1||jd>(jm<=6?31:jm<=11?30:30))return '';
  let y=jy+1595,days=-355668+365*y+Math.floor(y/33)*8+Math.floor((y%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){days--;gy+=100*Math.floor(days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return gm<=12?weekdays[new Date(gy,gm-1,gd,12).getDay()]:'';
 }
 function controls(){
  const form=document.getElementById('workForm'),box=document.getElementById('workDetails');
  return {form,box,cb:document.getElementById('fix303Leave'),date:box?.querySelector('[name="تاریخ"]'),field:box?.querySelector('textarea[name="مرخصی"]'),hint:document.getElementById('fix303LeaveDay')};
 }
 function update(){
  const x=controls();if(!x.form||!x.box||!x.cb)return;
  const leave=x.cb.checked;
  ['شروع','پایان','تعمیر','جریمه','صبحانه','ناهار'].forEach(name=>{
   const el=x.box.querySelector('[name="'+name+'"]');if(!el)return;
   el.disabled=leave;if(leave)el.value='';
  });
  ['applyBreakfastDeduction','applyLunchDeduction'].forEach(id=>{
   const el=document.getElementById(id);if(el){el.disabled=leave;if(leave)el.checked=false;}
  });
  const calc=x.form.querySelector('button[onclick="calcWorkTime()"]');if(calc)calc.disabled=leave;
  if(!leave){if(x.field&&x.field.value!=='')x.field.value='';if(x.hint&&x.hint.textContent!=='')x.hint.textContent='';return;}
  if(!x.date||!x.field)return;
  const day=weekday(x.date.value);
  if(!day){const msg='تاریخ شمسی را به شکل سال/ماه/روز بررسی کنید.';if(x.hint&&x.hint.textContent!==msg)x.hint.textContent=msg;return;}
  x.field.disabled=false;if(x.field.value!==day)x.field.value=day;
  const msg='روز هفته: '+day;if(x.hint&&x.hint.textContent!==msg)x.hint.textContent=msg;
 }
 function install(){
  const x=controls();if(!x.form||!x.box)return;
  let cb=x.cb;
  if(!cb){
   const label=document.createElement('label');label.style.cssText='display:flex;gap:8px;align-items:center;margin:8px 0;font-weight:600';
   label.innerHTML='<input id="fix303Leave" type="checkbox"> مرخصی (روز هفته نمایش داده شود)';
   const hint=document.createElement('div');hint.id='fix303LeaveDay';hint.style.cssText='font-weight:bold;margin:6px 0';
   x.box.insertBefore(hint,x.box.firstChild);x.box.insertBefore(label,hint);cb=label.querySelector('#fix303Leave');
  }
  if(cb&&!cb.dataset.fix563){cb.dataset.fix563='1';cb.addEventListener('change',update);}
  const hint=document.getElementById('fix303LeaveDay');
  if(hint&&!hint.dataset.fix563TextGuard){
   const descriptor=Object.getOwnPropertyDescriptor(Node.prototype,'textContent');
   if(descriptor?.get&&descriptor?.set){
    Object.defineProperty(hint,'textContent',{configurable:true,get(){return descriptor.get.call(this)},set(value){const next=String(value??'');if(descriptor.get.call(this)!==next)descriptor.set.call(this,next)}});
    hint.dataset.fix563TextGuard='1';
   }
  }
  const date=x.box.querySelector('[name="تاریخ"]');
  if(date&&!date.dataset.fix563){date.dataset.fix563='1';['input','change','blur'].forEach(ev=>date.addEventListener(ev,update));}
  update();
 }
 const originalFill=window.fillDriverWorkDetails;
 if(typeof originalFill==='function'&&!originalFill.__fix563){
  const wrapped=function(){const result=originalFill.apply(this,arguments);install();return result;};
  wrapped.__fix563=true;window.fillDriverWorkDetails=wrapped;
 }
 const originalRefresh=window.refreshWorkForm;
 if(typeof originalRefresh==='function'&&!originalRefresh.__fix563){
  const wrapped=function(){const result=originalRefresh.apply(this,arguments);install();return result;};
  wrapped.__fix563=true;window.refreshWorkForm=wrapped;
 }
 const originalRegistration=window.driverWorkRegistrationPage;
 if(typeof originalRegistration==='function'&&!originalRegistration.__fix563){
  const wrapped=function(){const result=originalRegistration.apply(this,arguments);install();return result;};
  wrapped.__fix563=true;window.driverWorkRegistrationPage=wrapped;
 }
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){e.stopImmediatePropagation();update();return;}
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))update();
 },true);
 document.addEventListener('change',e=>{if(e.target?.id==='workDriver')install();},true);
 document.addEventListener('input',e=>{if(e.target?.matches?.('#workDetails [name="تاریخ"]'))update()},true);
 install();
})();
'''
for p in TARGETS:
    s=p.read_text(encoding='utf-8')
    if MARKER in s:s=s[:s.index(MARKER)].rstrip()+'\n'
    s=s.rstrip()+'\n\n'+PATCH.strip()+'\n'
    p.write_text(s,encoding='utf-8')
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:raise SystemExit('FIX563: runtime mirrors differ')
for p in TARGETS:
    s=p.read_text(encoding='utf-8')
    if MARKER not in s or 'window.fillDriverWorkDetails=wrapped' not in s:raise SystemExit('FIX563 audit failed')
print('FIX563 applied: active driver form leave control and weekday binding.')
