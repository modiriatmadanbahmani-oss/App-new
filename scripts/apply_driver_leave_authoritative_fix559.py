from pathlib import Path
import hashlib

TARGETS = [
    Path("patches.js"),
    Path("WEB_VERSION/patches.js"),
    Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX559: runtime patches.js mirror missing")

PATCH = r"""
/* FIX559: single authoritative leave checkbox/date/submit flow for the active driver form. */
(function fix559AuthoritativeDriverLeave(){
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]).replace(/[٠-٩]/g,d=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(d)]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const names=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function parts(value){
  const raw=en(value).replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069\u00a0]/g,' ').trim();
  const m=raw.match(/(13\d{2}|14\d{2})\s*[\/٫.\-]\s*(\d{1,2})\s*[\/٫.\-]\s*(\d{1,2})/);
  if(!m)return null;
  const y=+m[1],mo=+m[2],d=+m[3];
  if(mo<1||mo>12||d<1||d>(mo<=6?31:mo<=11?30:30))return null;
  return {y,mo,d};
 }
 function jalaliWeekday(value){
  const p=parts(value);if(!p)return '';
  let jy=p.y+1595;
  let days=-355668+365*jy+Math.floor(jy/33)*8+Math.floor((jy%33+3)/4)+p.d+(p.mo<7?(p.mo-1)*31:(p.mo-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){days-=1;gy+=100*Math.floor(days/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];let gm=1;
  while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  if(gm>12)return '';
  return names[new Date(gy,gm-1,gd,12).getDay()];
 }
 function current(){
  const form=document.getElementById('workForm'),box=document.getElementById('workDetails');
  return {form,box,cb:document.getElementById('fix303Leave'),date:box?.querySelector('[name="تاریخ"]'),field:box?.querySelector('textarea[name="مرخصی"]'),display:document.getElementById('fix303LeaveDay')};
 }
 function update(){
  const x=current();if(!x.box||!x.cb?.checked)return;
  if(x.date){
   const p=parts(x.date.value);
   if(p)x.date.value=fa(p.y+'/'+String(p.mo).padStart(2,'0')+'/'+String(p.d).padStart(2,'0'));
   x.date.type='text';x.date.setAttribute('dir','ltr');x.date.setAttribute('lang','fa');
   x.date.style.direction='ltr';x.date.style.textAlign='center';x.date.style.unicodeBidi='isolate';
  }
  const day=jalaliWeekday(x.date?.value||'');
  if(!day){if(x.display)x.display.textContent='تاریخ شمسی معتبر نیست؛ تاریخ را دوباره انتخاب کنید.';return}
  if(x.field){x.field.disabled=false;x.field.value=day;}
  if(x.display)x.display.textContent='روز هفته: '+day;
 }
 function install(){
  const x=current();
  if(x.date){x.date.type='text';x.date.setAttribute('inputmode','numeric');x.date.setAttribute('placeholder','۱۴۰۵/۰۱/۰۱');x.date.setAttribute('dir','ltr');x.date.style.textAlign='center';}
  if(x.cb?.checked)update();
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'){
   e.preventDefault();e.stopImmediatePropagation();
   const x=current(),leave=!!e.target.checked;
   ['شروع','پایان','تعمیر','جریمه','صبحانه','ناهار'].forEach(name=>{const el=x.box?.querySelector('[name="'+name+'"]');if(el){el.disabled=leave;if(leave)el.value='';}});
   ['applyBreakfastDeduction','applyLunchDeduction'].forEach(id=>{const el=document.getElementById(id);if(el){if(leave)el.checked=false;el.disabled=leave;}});
   const calc=document.querySelector('#workForm button[onclick="calcWorkTime()"]');if(calc)calc.disabled=leave;
   if(leave)setTimeout(update,0);
   else {if(x.field)x.field.value='';if(x.display)x.display.textContent='';}
   return;
  }
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(update,0);
 },true);
 document.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(update,0);
 },true);
 document.addEventListener('submit',e=>{
  const form=e.target;if(!form||form.id!=='workForm')return;
  const x=current();if(!x.cb?.checked)return;
  e.preventDefault();e.stopImmediatePropagation();
  (async()=>{
   const button=form.querySelector('button.save');
   if(button){button.disabled=true;button.textContent='در حال ثبت مرخصی...'}
   try{
    update();
    const day=jalaliWeekday(x.date?.value||'');
    if(!day)throw new Error('تاریخ شمسی معتبر نیست؛ ابتدا تاریخ مرخصی را انتخاب کنید.');
    const driver=String(form.querySelector('[name="نام راننده"]')?.value||'').trim();
    if(!driver)throw new Error('ابتدا راننده را انتخاب کنید.');
    let row=typeof window.fileInputsToData==='function'?await window.fileInputsToData(form):Object.fromEntries(new FormData(form));
    row['نام راننده']=driver;row['تاریخ']=x.date.value;row['مرخصی']=day;row['روز مرخصی']=day;
    row['مرخصی ثبت شده']='بله';row['وضعیت کارکرد']='مرخصی';
    row['کارکرد خالص (دقیقه)']=0;row['کارکرد خالص']='مرخصی';row['مبلغ کارکرد برآوردی']=0;
    row['کسر صبحانه اعمال شود']='خیر';row['کسر ناهار اعمال شود']='خیر';
    row['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||row['امضاء روزانه راننده']||'';
    row._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
    const key='records:کارکرد راننده‌ها';
    let rows=typeof window.load==='function'?window.load(key):JSON.parse(localStorage.getItem(key)||'[]');
    if(!Array.isArray(rows))rows=[];
    rows.unshift(row);localStorage.setItem(key,JSON.stringify(rows));
    window.appToast?.('مرخصی روز '+day+' برای '+driver+' ثبت شد.');
    window.driverWorkPage?.();
   }catch(err){console.error('FIX559 leave save failed',err);window.appToast?.(err.message||'ثبت مرخصی ناموفق بود.')}
   finally{if(button&&button.isConnected){button.disabled=false;button.textContent='ذخیره کارکرد'}}
  })();
 },true);
 const root=document.getElementById('view');
 if(root&&!root.dataset.fix559LeaveObserver){root.dataset.fix559LeaveObserver='1';new MutationObserver(install).observe(root,{childList:true,subtree:true});}
 install();
})();
"""
MARKER = "/* FIX559: single authoritative leave checkbox/date/submit flow"
for path in TARGETS:
    source = path.read_text(encoding="utf-8")
    if MARKER in source:
        source = source[:source.index(MARKER)].rstrip() + "\n"
    path.write_text(source.rstrip() + "\n\n" + PATCH.strip() + "\n", encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}) != 1:
    raise SystemExit("FIX559: runtime patches.js mirrors differ")
for path in TARGETS:
    source=path.read_text(encoding="utf-8")
    for token in ("FIX559: single authoritative leave checkbox/date/submit flow","jalaliWeekday","textarea[name=\"مرخصی\"]"):
        if token not in source: raise SystemExit("FIX559 audit missing: "+token)
print("FIX559 applied: one capture-phase handler owns leave UI, selected Jalali weekday, and leave save.")
