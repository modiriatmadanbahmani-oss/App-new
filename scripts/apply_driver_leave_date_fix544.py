from pathlib import Path
import hashlib

ROOT=Path(".")
TARGETS=[ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX544: runtime patches.js mirror missing")

PATCH=r"""
/* FIX544: selected-date leave weekday, leave-only save path, and stable Jalali search field order. */
(function fix544DriverLeaveAndDateOrder(){
 if(window.__FIX544__)return;window.__FIX544__=true;
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]).replace(/[٠-٩]/g,d=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const clean=v=>String(v??'').replace(/[ي]/g,'ی').replace(/[ك]/g,'ک').replace(/\s+/g,' ').trim();
 const weekdays=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function jalaliToGregorian(jy,jm,jd){
  jy+=1595;let days=-355668+365*jy+Math.floor(jy/33)*8+Math.floor((jy%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor(--days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return new Date(gy,gm-1,gd,12);
 }
 function weekdayFor(value){
  const m=en(value).replace(/[\/\-٫]/g,'.').match(/(1[34]\d{2})[.](\d{1,2})[.](\d{1,2})/);
  if(!m)return '';
  const d=jalaliToGregorian(+m[1],+m[2],+m[3]);
  return weekdays[d.getDay()];
 }
 function formOf(el){return el?.closest?.('#workForm')||document.getElementById('workForm')}
 function leaveField(form){return form?.querySelector('[name="مرخصی"]')||form?.querySelector('[name="توضیحات"]')||null}
 function refreshLeaveWeekday(form){
  if(!form)return;
  const cb=document.getElementById('fix303Leave');
  if(!cb?.checked)return;
  const date=form.querySelector('[name="تاریخ"]'),day=weekdayFor(date?.value||'');
  const field=leaveField(form),display=document.getElementById('fix303LeaveDay');
  if(day){
   if(field){field.value=day;field.dataset.fix544AutoWeekday=day;field.dispatchEvent(new Event('input',{bubbles:true}));}
   if(display)display.textContent='روز هفته: '+day;
  }else if(display)display.textContent='تاریخ شمسی را بررسی کنید';
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){setTimeout(()=>refreshLeaveWeekday(formOf(e.target)),0);return}
  if(e.target?.matches?.('#workForm [name="تاریخ"]'))setTimeout(()=>refreshLeaveWeekday(formOf(e.target)),0);
 },true);
 document.addEventListener('input',e=>{
  if(e.target?.matches?.('#workForm [name="تاریخ"]'))setTimeout(()=>refreshLeaveWeekday(formOf(e.target)),0);
 },true);
 window.fix544SaveLeave=async function(form){
  const button=form.querySelector('button.save');
  if(button){button.disabled=true;button.dataset.fix544Text=button.textContent;button.textContent='در حال ثبت مرخصی...'}
  try{
   refreshLeaveWeekday(form);
   const date=clean(form.querySelector('[name="تاریخ"]')?.value||''),day=weekdayFor(date);
   if(!date||!day)throw new Error('تاریخ شمسی معتبر نیست؛ ابتدا تاریخ روز مرخصی را انتخاب کنید.');
   const driver=clean(form.querySelector('[name="نام راننده"]')?.value||'');
   if(!driver)throw new Error('ابتدا راننده را انتخاب کنید.');
   const r=typeof window.fileInputsToData==='function'?await window.fileInputsToData(form):Object.fromEntries(new FormData(form));
   r['نام راننده']=driver;r['تاریخ']=date;
   r['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||r['امضاء روزانه راننده']||'';
   r['کسر صبحانه اعمال شود']='خیر';r['کسر ناهار اعمال شود']='خیر';
   r['مرخصی']='on';r['روز مرخصی']=day;r['وضعیت کارکرد']='مرخصی';
   r['کارکرد خالص (دقیقه)']=0;r['کارکرد خالص']='مرخصی';r['مبلغ کارکرد برآوردی']=0;
   r._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
   const key='records:کارکرد راننده‌ها';
   let rows=typeof window.load==='function'?window.load(key):[];
   if(!Array.isArray(rows))rows=JSON.parse(localStorage.getItem(key)||'[]');
   if(!Array.isArray(rows))throw new Error('فهرست سوابق کارکرد معتبر نیست.');
   rows.unshift(r);localStorage.setItem(key,JSON.stringify(rows));
   window.appToast?.('روز مرخصی '+day+' برای '+driver+' ثبت شد.');
   if(typeof window.driverWorkPage==='function')window.driverWorkPage();
  }catch(err){console.error('FIX544 leave save',err);window.appToast?.(err.message||'ثبت مرخصی ناموفق بود.');}
  finally{if(button&&button.isConnected){button.disabled=false;button.textContent=button.dataset.fix544Text||'ذخیره کارکرد'}}
 };
 function normalizeSearchDate(el){
  if(!el)return;
  let raw=en(el.value||'').trim().replace(/[\/\-]/g,'٫');
  const m=raw.match(/(1[34]\d{2})٫(\d{1,2})٫(\d{1,2})/);
  if(m)el.value=fa(m[1]+'٫'+String(m[2]).padStart(2,'0')+'٫'+String(m[3]).padStart(2,'0'));
  el.type='text';el.setAttribute('dir','ltr');el.setAttribute('lang','fa');
  el.style.direction='ltr';el.style.textAlign='center';el.style.unicodeBidi='isolate';
  el.style.fontVariantNumeric='tabular-nums';el.style.letterSpacing='normal';
 }
 function normalizeReportDates(){
  ['dwReportFrom','dwReportTo'].forEach(id=>normalizeSearchDate(document.getElementById(id)));
 }
 const oldPage=window.driverWorkReportsPage;
 if(typeof oldPage==='function'&&!oldPage.__fix544){
  const wrapped=function(){const result=oldPage.apply(this,arguments);[0,60,180,400].forEach(ms=>setTimeout(normalizeReportDates,ms));return result};
  wrapped.__fix544=true;window.driverWorkReportsPage=wrapped;
 }
 document.addEventListener('input',e=>{if(e.target?.id==='dwReportFrom'||e.target?.id==='dwReportTo')normalizeSearchDate(e.target)},true);
 document.addEventListener('change',e=>{if(e.target?.id==='dwReportFrom'||e.target?.id==='dwReportTo'){normalizeSearchDate(e.target);window.buildDriverReport?.()}},true);
 document.addEventListener('blur',e=>{if(e.target?.id==='dwReportFrom'||e.target?.id==='dwReportTo')normalizeSearchDate(e.target)},true);
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix544DateObserver){
  root.dataset.fix544DateObserver='1';
  new MutationObserver(()=>{if(document.getElementById('dwReportFrom'))normalizeReportDates()}).observe(root,{childList:true,subtree:true});
 }
 const style=document.createElement('style');
 style.textContent='#dwReportFrom,#dwReportTo{direction:ltr!important;text-align:center!important;unicode-bidi:isolate!important;font-variant-numeric:tabular-nums!important;letter-spacing:normal!important}';
 document.head.appendChild(style);
})();

/* FIX548: final driver leave UI correction after legacy FIX303/FIX305/FIX306 handlers. */
(function fix548FinalLeaveWeekday(){
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]).replace(/[٠-٩]/g,d=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const names=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function selectedWeekday(value){
  const v=en(value).trim().replace(/[\/\-٫.]/g,'/');
  const m=v.match(/^(1[34]\d{2})\/(\d{1,2})\/(\d{1,2})$/);
  if(!m)return '';
  const jy=+m[1],jm=+m[2],jd=+m[3];
  if(jm<1||jm>12||jd<1||jd>(jm<=6?31:jm<=11?30:30))return '';
  let y=jy+1595,days=-355668+365*y+Math.floor(y/33)*8+Math.floor((y%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor(--days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return names[new Date(gy,gm-1,gd,12).getDay()];
 }
 function details(){return document.getElementById('workDetails')}
 function update(){
  const box=details(),cb=document.getElementById('fix303Leave');
  if(!box)return;
  const date=box.querySelector('input[name="تاریخ"]');
  if(date){
   date.type='text';date.setAttribute('dir','ltr');date.setAttribute('lang','fa');
   date.style.direction='ltr';date.style.textAlign='center';date.style.unicodeBidi='isolate';
   date.style.fontVariantNumeric='tabular-nums';
   date.value=fa(date.value);
  }
  if(!cb?.checked)return;
  const field=box.querySelector('textarea[name="مرخصی"]');
  const display=document.getElementById('fix303LeaveDay');
  const day=selectedWeekday(date?.value||'');
  if(!day){if(display)display.textContent='تاریخ شمسی را بررسی کنید';return}
  if(field){
   field.disabled=false;
   if(field.value!==day){field.value=day;field.dispatchEvent(new Event('input',{bubbles:true}));field.dispatchEvent(new Event('change',{bubbles:true}));}
  }
  if(display)display.textContent='روز هفته: '+day;
 }
 function install(){
  const cb=document.getElementById('fix303Leave'),date=details()?.querySelector('input[name="تاریخ"]');
  if(cb&&!cb.dataset.fix548){
   cb.dataset.fix548='1';
   cb.addEventListener('change',()=>setTimeout(update,0));
  }
  if(date&&!date.dataset.fix548){
   date.dataset.fix548='1';
   ['input','change','blur'].forEach(ev=>date.addEventListener(ev,()=>setTimeout(update,0)));
  }
  if(cb?.checked)setTimeout(update,0);
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'||e.target?.matches?.('#workDetails input[name="تاریخ"]')){install();setTimeout(update,0)}
 },true);
 document.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails input[name="تاریخ"]'))setTimeout(update,0);
 },true);
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix548Observer){
  root.dataset.fix548Observer='1';
  new MutationObserver(install).observe(root,{childList:true,subtree:true});
 }
 install();
 window.fix544SaveLeave=async function(form){
  const button=form?.querySelector('button.save');
  if(button){button.disabled=true;button.dataset.fix548Text=button.textContent;button.textContent='در حال ثبت مرخصی...'}
  try{
   const box=details(),date=box?.querySelector('input[name="تاریخ"]')?.value||'';
   const day=selectedWeekday(date);
   if(!day)throw new Error('تاریخ شمسی معتبر نیست؛ تاریخ را به شکل سال/ماه/روز بررسی کنید.');
   const driver=String(form?.querySelector('[name="نام راننده"]')?.value||'').trim();
   if(!driver)throw new Error('ابتدا راننده را انتخاب کنید.');
   const field=box?.querySelector('textarea[name="مرخصی"]');
   if(field){field.disabled=false;field.value=day}
   const r=typeof window.fileInputsToData==='function'?await window.fileInputsToData(form):Object.fromEntries(new FormData(form));
   r['نام راننده']=driver;r['تاریخ']=date;r['مرخصی']=day;r['روز مرخصی']=day;r['وضعیت کارکرد']='مرخصی';r['مرخصی ثبت شده']='بله';
   r['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||r['امضاء روزانه راننده']||'';
   r['کسر صبحانه اعمال شود']='خیر';r['کسر ناهار اعمال شود']='خیر';
   r['کارکرد خالص (دقیقه)']=0;r['کارکرد خالص']='مرخصی';r['مبلغ کارکرد برآوردی']=0;
   r._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
   const key='records:کارکرد راننده‌ها';
   let rows=typeof window.load==='function'?window.load(key):[];
   if(!Array.isArray(rows))rows=JSON.parse(localStorage.getItem(key)||'[]');
   if(!Array.isArray(rows))throw new Error('فهرست سوابق کارکرد معتبر نیست.');
   rows.unshift(r);localStorage.setItem(key,JSON.stringify(rows));
   window.appToast?.('مرخصی روز '+day+' برای '+driver+' ثبت شد.');
   if(typeof window.driverWorkPage==='function')window.driverWorkPage();
  }catch(err){console.error('FIX548 leave save',err);window.appToast?.(err.message||'ثبت مرخصی ناموفق بود.')}
  finally{if(button&&button.isConnected){button.disabled=false;button.textContent=button.dataset.fix548Text||'ذخیره کارکرد'}}
 };
})();

"""

def patch(data):
    s=data.decode("utf-8")
    marker="/* FIX544: selected-date leave weekday"
    if marker in s:s=s[:s.index(marker)].rstrip()+"\n\n"
    old="if(!form||form.id!=='workForm')return;\n  e.preventDefault();e.stopImmediatePropagation();"
    new="if(!form||form.id!=='workForm')return;\n  if(window.fix544SaveLeave&&document.getElementById('fix303Leave')?.checked){e.preventDefault();e.stopImmediatePropagation();window.fix544SaveLeave(form);return;}\n  e.preventDefault();e.stopImmediatePropagation();"
    if old not in s:raise SystemExit("FIX544 could not hook active FIX511 submit listener")
    s=s.replace(old,new,1)
    return (s+PATCH.strip()+"\n").encode("utf-8")

for p in TARGETS:p.write_bytes(patch(p.read_bytes()))
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
    raise SystemExit("FIX544 runtime mirrors differ")
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    for token in ("FIX544: selected-date leave weekday","refreshLeaveWeekday","weekdayFor","normalizeSearchDate"):
        if token not in s:raise SystemExit("FIX544 audit marker missing: "+token)
print("FIX544 applied: selected Jalali weekday on leave, leave-only save without start/end times, and LTR year-month-day report dates.")
