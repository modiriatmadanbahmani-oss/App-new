from pathlib import Path
import hashlib

TARGETS = [
    Path("patches.js"),
    Path("WEB_VERSION/patches.js"),
    Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX561: runtime patch mirrors missing")

PATCH = r"""
/* FIX561: reliable selected-date leave weekday and non-blocking save. */
(function fix561DriverLeave(){
 const digits=s=>String(s??'').replace(/[۰-۹٠-٩]/g,c=> '۰۱۲۳۴۵۶۷۸۹'[('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩'.indexOf(c)%10)]);
 const ascii=s=>String(s??'').replace(/[۰-۹]/g,c=>String('۰۱۲۳۴۵۶۷۸۹'.indexOf(c))).replace(/[٠-٩]/g,c=>String('٠١٢٣٤٥٦٧٨٩'.indexOf(c)));
 const weekdays=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function weekday(value){
  const v=ascii(value).replace(/[٫.\-]/g,'/').replace(/\s/g,'');
  const m=v.match(/(13\d{2}|14\d{2})\/(\d{1,2})\/(\d{1,2})/);
  if(!m)return '';
  const y=+m[1],mo=+m[2],d=+m[3];
  if(mo<1||mo>12||d<1||d>(mo<=6?31:mo<=11?30:30))return '';
  let jy=y+1595,days=-355668+365*jy+Math.floor(jy/33)*8+Math.floor((jy%33+3)/4)+d+(mo<7?(mo-1)*31:(mo-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){days--;gy+=100*Math.floor(days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1,leap=gy%4===0&&(gy%100!==0||gy%400===0),md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31],gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  return gm<=12?weekdays[new Date(gy,gm-1,gd,12).getDay()]:'';
 }
 function get(){
  const form=document.getElementById('workForm'),box=document.getElementById('workDetails');
  return {form,box,cb:document.getElementById('fix303Leave'),date:box?.querySelector('[name="تاریخ"]'),field:box?.querySelector('textarea[name="مرخصی"]'),hint:document.getElementById('fix303LeaveDay')};
 }
 function update(){
  const x=get();if(!x.cb?.checked||!x.date||!x.field)return;
  const day=weekday(x.date.value);
  if(day){x.field.disabled=false;x.field.value=day;x.field.dispatchEvent(new Event('input',{bubbles:true}));x.field.dispatchEvent(new Event('change',{bubbles:true}));if(x.hint)x.hint.textContent='روز هفته: '+day;}
  else if(x.hint)x.hint.textContent='تاریخ شمسی را به شکل سال/ماه/روز بررسی کنید.';
 }
 // Window capture runs before the older document-level handler that stops propagation.
 window.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){const x=get();if(e.target.checked){setTimeout(update,0)}else{if(x.field)x.field.value='';if(x.hint)x.hint.textContent='';}}
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(update,0);
 },true);
 window.addEventListener('input',e=>{if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(update,0)},true);
 window.addEventListener('click',e=>{if(e.target?.closest?.('#workForm button.save')&&get().cb?.checked)setTimeout(update,0)},true);

 // FIX511 routes leave submissions through this function. Do not call fileInputsToData:
 // leave records have no required file payload, and that async conversion caused the freeze.
 window.fix544SaveLeave=function(form){
  const x=get(),button=form?.querySelector('button.save');
  if(button){button.disabled=true;button.textContent='در حال ثبت مرخصی...'}
  try{
   update();
   const day=weekday(x.date?.value||'');
   if(!day)throw new Error('تاریخ شمسی معتبر نیست؛ تاریخ را دوباره انتخاب کنید.');
   const driver=String(form?.querySelector('[name="نام راننده"]')?.value||'').trim();
   if(!driver)throw new Error('ابتدا راننده را انتخاب کنید.');
   const row=Object.fromEntries(new FormData(form));
   row['نام راننده']=driver;row['تاریخ']=x.date.value;row['مرخصی']=day;row['روز مرخصی']=day;
   row['مرخصی ثبت شده']='بله';row['وضعیت کارکرد']='مرخصی';
   row['کارکرد خالص (دقیقه)']=0;row['کارکرد خالص']='مرخصی';row['مبلغ کارکرد برآوردی']=0;
   row['کسر صبحانه اعمال شود']='خیر';row['کسر ناهار اعمال شود']='خیر';
   row['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||'';
   row._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
   const key='records:کارکرد راننده‌ها';
   let rows;
   try{rows=typeof window.load==='function'?window.load(key):JSON.parse(localStorage.getItem(key)||'[]')}catch(_){rows=JSON.parse(localStorage.getItem(key)||'[]')}
   if(!Array.isArray(rows))rows=[];
   rows.unshift(row);
   localStorage.setItem(key,JSON.stringify(rows));
   window.appToast?.('مرخصی روز '+day+' برای '+driver+' ثبت شد.');
   if(typeof window.driverWorkPage==='function')window.driverWorkPage();
  }catch(err){console.error('FIX561 leave save',err);window.appToast?.(err.message||'ذخیره مرخصی انجام نشد.')}
  finally{if(button&&button.isConnected){button.disabled=false;button.textContent='ذخیره کارکرد'}}
 };
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix561Observer){root.dataset.fix561Observer='1';new MutationObserver(()=>{if(get().cb?.checked)update()}).observe(root,{childList:true,subtree:true});}
 if(get().cb?.checked)update();
})();
"""
for path in TARGETS:
    source=path.read_text(encoding="utf-8")
    marker="/* FIX561: reliable selected-date leave weekday and non-blocking save. */"
    if marker in source:
        source=source[:source.index(marker)].rstrip()+"\n"
    path.write_text(source.rstrip()+"\n\n"+PATCH.strip()+"\n",encoding="utf-8")
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}
if len(hashes)!=1: raise SystemExit("FIX561: runtime mirrors differ")
for p in TARGETS:
    s=p.read_text(encoding="utf-8")
    if "window.fix544SaveLeave=function(form)" not in s or "FIX561" not in s: raise SystemExit("FIX561 audit failed")
print("FIX561 applied: weekday uses selected Jalali date; leave save bypasses file conversion and is synchronous.")
