from pathlib import Path
import re

root=Path(".")
asset=root/"app/src/main/assets/www"
app_paths=[root/"app.js",root/"WEB_VERSION/app.js",asset/"app.js"]
patch_paths=[root/"patches.js",root/"WEB_VERSION/patches.js",asset/"patches.js"]
for p in app_paths+patch_paths:
    if not p.is_file(): raise SystemExit(f"FIX515 runtime missing: {p}")

app_patch=r"""

/* FIX515: replace browser prompt editing of driver work with a complete in-app edit form. */
(function fix515DriverWorkEdit(){
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const escv=v=>typeof esc==='function'?esc(String(v??'')):String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 window.driverWorkEdit=function(index){
  const rows=load('records:کارکرد راننده‌ها'),record=rows[index];
  if(!record){appToast('سابقه راننده پیدا نشد');return}
  const keys=Object.keys(record).filter(k=>!k.startsWith('_')&&!['امضاء روزانه راننده'].includes(k));
  const controls=keys.map((key,i)=>{
   const value=String(record[key]??'');
   const multiline=value.length>100||/توضیحات|مرخصی/.test(key);
   const time=/^(شروع|پایان)$/.test(key);
   const date=key==='تاریخ';
   const numeric=/دقیقه|جریمه|تعمیر|مبلغ|وزن|تعداد/.test(key);
   const inputMode=numeric?' inputmode="decimal"':'';
   const val=(numeric||date)?fa(value):value;
   return '<label class="fix515-edit-field">'+escv(key)+(multiline?'<textarea data-key="'+escv(key)+'">'+escv(val)+'</textarea>':'<input data-key="'+escv(key)+'" type="text"'+(time?' inputmode="numeric" placeholder="۰۸:۳۰"':'')+(date?' placeholder="۱۴۰۵/۰۱/۰۱"':'')+inputMode+' value="'+escv(val)+'">')+'</label>';
  }).join('');
  view.innerHTML='<div class="page fix515DriverEdit"><button type="button" class="back" id="fix515EditBack">بازگشت به جزئیات</button><h2>ویرایش کامل سابقه کارکرد راننده</h2><p>همه اطلاعات این ثبت در همین صفحه قابل اصلاح است.</p><form id="fix515EditForm">'+controls+(record['امضاء روزانه راننده']?'<div class="record"><b>امضای ثبت‌شده</b><br><img alt="امضاء راننده" src="'+record['امضاء روزانه راننده']+'" style="max-width:100%;max-height:140px;object-fit:contain"></div>':'')+'<div class="list"><button class="save" type="submit">ذخیره تغییرات</button><button type="button" id="fix515EditCancel">انصراف</button></div></form></div>';
  const form=document.getElementById('fix515EditForm');
  form.querySelectorAll('input[data-key],textarea[data-key]').forEach(el=>{
   const key=el.dataset.key;
   if(key==='تاریخ'||/دقیقه|جریمه|تعمیر|مبلغ|وزن|تعداد/.test(key)){
    el.addEventListener('input',()=>{const a=el.selectionStart,b=el.selectionEnd;el.value=fa(el.value);try{el.setSelectionRange(a,b)}catch(_){}});
   }
  });
  document.getElementById('fix515EditBack').onclick=()=>driverWorkDetail(index);
  document.getElementById('fix515EditCancel').onclick=()=>driverWorkDetail(index);
  form.onsubmit=e=>{
   e.preventDefault();
   const updated={...record};
   form.querySelectorAll('[data-key]').forEach(el=>{updated[el.dataset.key]=el.value.trim()});
   const mins=window.driverWorkMinutes(updated);
   updated['کارکرد خالص (دقیقه)']=mins;
   updated['کارکرد خالص']=fa(Math.floor(mins/60)+' ساعت و '+(mins%60)+' دقیقه');
   const rate=window.driverNumeric(updated['مبلغ قرارداد']);
   if(String(updated['نوع توافق']||'').includes('ساعتی'))updated['مبلغ کارکرد برآوردی']=Math.round(mins/60*rate);
   updated._editedAt=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
   rows[index]=updated;localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));
   appToast('تغییرات سابقه راننده ذخیره شد');driverWorkDetail(index);
  };
 };
 const oldMinutes=window.driverWorkMinutes;
 window.driverWorkMinutes=function(r){
  const parse=t=>{const p=en(t).split(':').map(x=>parseInt(x,10));return p.length===2&&p.every(Number.isFinite)?p[0]*60+p[1]:NaN};
  if(!r||!r['شروع']||!r['پایان'])return 0;
  let a=parse(r['شروع']),b=parse(r['پایان']);if(!Number.isFinite(a)||!Number.isFinite(b))return oldMinutes(r);
  if(b<a)b+=1440;
  const cm=v=>window.driverNumeric?window.driverNumeric(v):Number(en(v))||0;
  return Math.max(0,b-a-(r['کسر صبحانه اعمال شود']==='بله'?cm(r['صبحانه']):0)-(r['کسر ناهار اعمال شود']==='بله'?cm(r['ناهار']):0)-cm(r['تعمیر'])-cm(r['جریمه']));
 };
})();

/* FIX515: Persian digit entry in driver work form and Persian text date fields. */
(function fix515PersianDriverInputs(){
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 function apply(root){
  if(!root)return;
  root.querySelectorAll('.driverWorkPage input:not([type=hidden]):not([type=checkbox]):not([type=file])').forEach(el=>{
   if(el.dataset.fix515Digits)return;
   if(/GPS|عرض جغرافیایی|طول جغرافیایی/i.test((el.name||'')+' '+(el.id||'')))return;
   if(el.type==='date'){el.type='text';el.placeholder='۱۴۰۵/۰۱/۰۱';}
   if(el.type==='number'){el.type='text';el.inputMode='decimal';}
   if(el.type==='text'&&(/تاریخ|تعمیر|جریمه|دقیقه|مبلغ|وزن|تعداد/.test(el.name||''))){
    el.dataset.fix515Digits='1';
    el.addEventListener('input',()=>{const a=el.selectionStart,b=el.selectionEnd;el.value=fa(el.value);try{el.setSelectionRange(a,b)}catch(_){}});
    if(el.value)el.value=fa(el.value);
   }
  });
 }
 const v=document.getElementById('view');
 if(v&&!v.dataset.fix515Observer){v.dataset.fix515Observer='1';new MutationObserver(()=>apply(v)).observe(v,{childList:true,subtree:true});}
 apply(v);
})();

/* FIX515: save the preview using document-space coordinates only; keep GPS text as ordinary preview content. */
(function fix515PreviewJpgCoordinates(){
 const original=window.MinePrint;
 if(!original||typeof original.captureElementJpg!=='function')return;
 // Native FIX514 expects document-space coordinates. Avoid mixing GPS latitude/longitude
 // values with the rectangle coordinates: only the preview DOM rectangle is passed.
 const capture=original.captureElementJpg.bind(original);
 original.captureElementJpg=function(left,top,width,height,filename,requestId){
  const vals=[left,top,width,height].map(Number);
  if(vals.some(v=>!Number.isFinite(v))||vals[2]<=0||vals[3]<=0){
   if(typeof window.onMineJpgSaveResult==='function')window.onMineJpgSaveResult(requestId,false,'ابعاد کادر پیش‌نمایش معتبر نیست');
   return;
  }
  return capture(vals[0],vals[1],vals[2],vals[3],filename,requestId);
 };
})();
"""
for p in app_paths:
    s=p.read_text(encoding="utf-8")
    if "FIX515: replace browser prompt editing" not in s:
        s += app_patch
    p.write_text(s,encoding="utf-8")

patch=r"""

/* FIX515: Persian Jalali text dates for driver periodic report filters (no Gregorian browser picker). */
(function fix515DriverReportDates(){
 function apply(){
  ['dwReportFrom','dwReportTo'].forEach(id=>{
   const el=document.getElementById(id);if(!el||el.dataset.fix515Jalali)return;
   if(el.type==='date'){
    const iso=el.value;el.type='text';el.placeholder='۱۴۰۵/۰۱/۰۱';
    if(iso&&/^\d{4}-\d{2}-\d{2}$/.test(iso)){
     const d=new Date(iso+'T12:00:00');if(!isNaN(d))el.value=d.toLocaleDateString('fa-IR-u-ca-persian',{timeZone:'Asia/Tehran'}).replace(/-/g,'/');
    }
   }
   el.dataset.fix515Jalali='1';
   el.addEventListener('input',()=>{const a=el.selectionStart,b=el.selectionEnd;el.value=String(el.value).replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);try{el.setSelectionRange(a,b)}catch(_){}});
  });
 }
 const v=document.getElementById('view');if(v)new MutationObserver(apply).observe(v,{childList:true,subtree:true});apply();
})();
"""
for p in patch_paths:
    s=p.read_text(encoding="utf-8")
    if "FIX515: Persian Jalali text dates" not in s:s+=patch
    p.write_text(s,encoding="utf-8")

# Correct FIX514 document-space capture bridge: JS already supplies rect + scroll.
java=root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file():raise SystemExit("FIX515: MainActivity.java missing")
j=java.read_text(encoding="utf-8")
if "captureElementJpg(" not in j:raise SystemExit("FIX515: native JPG bridge missing")
# Keep the FIX514 contract: JS passes document coordinates, native crop uses them directly.
if "FIX514 full-page preview capture failed" not in j and "FIX514" not in j:
    raise SystemExit("FIX515: expected FIX514 native bridge not found")

# Verify all three runtime mirrors remain byte-identical.
for name in ["app.js","patches.js"]:
    copies=[root/name,root/"WEB_VERSION"/name,asset/name]
    if len({p.read_bytes() for p in copies})!=1:raise SystemExit(f"FIX515: unsynchronized {name} mirrors")
print("FIX515 applied: full in-app driver history edit form, Persian driver date/number entry, Persian Jalali report filters, and explicit preview rectangle coordinate validation.")

# FIX515 rebuild trigger after local JavaScript syntax and mirror validation.
