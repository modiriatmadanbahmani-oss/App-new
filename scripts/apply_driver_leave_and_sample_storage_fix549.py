from pathlib import Path
import hashlib

TARGETS = [
    Path("patches.js"),
    Path("WEB_VERSION/patches.js"),
    Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
    raise SystemExit("FIX549: runtime patches.js mirror missing")

PATCH = r"""
/* FIX549: robust selected Jalali leave weekday + compact all sample photos before localStorage save. */
(function fix549DriverLeaveAndSampleStorage(){
 if(window.__FIX549__)return;window.__FIX549__=true;
 const asciiDigits=s=>String(s??'')
  .replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d))
  .replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const faDigits=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[+d]);
 const weekNames=['یکشنبه','دوشنبه','سه‌شنبه','چهارشنبه','پنجشنبه','جمعه','شنبه'];
 function jalaliWeekday(raw){
  const clean=asciiDigits(raw).replace(/[\u200e\u200f\u202a-\u202e\u2066-\u2069\u00a0]/g,' ').trim();
  let m=clean.match(/(13\d{2}|14\d{2})\D{0,12}(\d{1,2})\D{0,12}(\d{1,2})/);
  if(!m){
   const iso=clean.match(/(20\d{2})-(\d{1,2})-(\d{1,2})/);
   if(iso){const d=new Date(+iso[1],+iso[2]-1,+iso[3],12);return Number.isNaN(d.getTime())?'':weekNames[d.getDay()]}
   return '';
  }
  const jy=+m[1],jm=+m[2],jd=+m[3];
  if(jm<1||jm>12||jd<1||jd>(jm<=6?31:jm<=11?30:30))return '';
  let jy2=jy+1595;
  let days=-355668+365*jy2+Math.floor(jy2/33)*8+Math.floor((jy2%33+3)/4)+jd+(jm<7?(jm-1)*31:(jm-7)*30+186);
  let gy=400*Math.floor(days/146097);days%=146097;
  if(days>36524){gy+=100*Math.floor((days-1)/36524);days%=36524;if(days>=365)days++}
  gy+=4*Math.floor(days/1461);days%=1461;
  if(days>365){gy+=Math.floor((days-1)/365);days=(days-1)%365}
  let gd=days+1;
  const leap=(gy%4===0&&gy%100!==0)||gy%400===0;
  const md=[0,31,leap?29:28,31,30,31,30,31,31,30,31,30,31];
  let gm=1;while(gm<=12&&gd>md[gm]){gd-=md[gm];gm++}
  if(gm>12)return '';
  return weekNames[new Date(gy,gm-1,gd,12).getDay()];
 }
 function updateLeave(){
  const details=document.getElementById('workDetails');
  const form=document.getElementById('workForm');
  const cb=document.getElementById('fix303Leave');
  if(!details||!cb?.checked)return;
  const date=details.querySelector('[name="تاریخ"]')||form?.querySelector('[name="تاریخ"]');
  const field=details.querySelector('textarea[name="مرخصی"]')||
              form?.querySelector('textarea[name="مرخصی"]')||
              details.querySelector('textarea[name="توضیحات"]');
  const display=document.getElementById('fix303LeaveDay');
  if(date){
   date.type='text';date.setAttribute('dir','ltr');date.setAttribute('lang','fa');
   date.style.direction='ltr';date.style.textAlign='center';date.style.unicodeBidi='isolate';
   date.style.fontVariantNumeric='tabular-nums';
  }
  const raw=date?.value||date?.getAttribute('value')||'';
  const day=jalaliWeekday(raw);
  if(!day){
   if(display)display.textContent='تاریخ انتخاب‌شده قابل تشخیص نیست؛ تاریخ شمسی را دوباره انتخاب کنید.';
   return;
  }
  if(field){
   field.disabled=false;
   field.value=day;
   field.dataset.fix549AutoWeekday=day;
   field.dispatchEvent(new Event('input',{bubbles:true}));
   field.dispatchEvent(new Event('change',{bubbles:true}));
  }
  if(display)display.textContent='روز هفته: '+day;
 }
 function installLeave(){
  const cb=document.getElementById('fix303Leave');
  const date=document.querySelector('#workDetails [name="تاریخ"]');
  if(cb&&!cb.dataset.fix549){
   cb.dataset.fix549='1';
   cb.addEventListener('change',()=>setTimeout(updateLeave,0));
  }
  if(date&&!date.dataset.fix549){
   date.dataset.fix549='1';
   ['input','change','blur'].forEach(ev=>date.addEventListener(ev,()=>setTimeout(updateLeave,0)));
  }
  if(cb?.checked)setTimeout(updateLeave,0);
 }
 document.addEventListener('change',e=>{
  if(e.target?.id==='fix303Leave'||e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(()=>{installLeave();updateLeave()},0);
 },true);
 document.addEventListener('input',e=>{
  if(e.target?.matches?.('#workDetails [name="تاریخ"]'))setTimeout(updateLeave,0);
 },true);
 const view=document.getElementById('view');
 if(view&&!view.dataset.fix549LeaveObserver){
  view.dataset.fix549LeaveObserver='1';
  new MutationObserver(installLeave).observe(view,{childList:true,subtree:true});
 }
 installLeave();
 window.fix549UpdateDriverLeave=updateLeave;

 // Images are kept as JPEG data URLs in the existing record format so old previews,
 // folders, reports and exports continue to work. All old and new photos are compacted
 // together before the single atomic localStorage write.
 const imageKeys=['عکس نمونه رگه','عکس پاکت ارسالی'];
 function compressPhoto(value,maxSide,quality){
  const objectValue=value&&typeof value==='object'&&!Array.isArray(value);
  const src=objectValue?value.data:value;
  if(typeof src!=='string'||!src.startsWith('data:image/'))return Promise.resolve(value);
  return new Promise(resolve=>{
   const im=new Image();
   im.onload=()=>{
    try{
     const scale=Math.min(1,maxSide/Math.max(im.naturalWidth||im.width,im.naturalHeight||im.height));
     const w=Math.max(1,Math.round((im.naturalWidth||im.width)*scale));
     const h=Math.max(1,Math.round((im.naturalHeight||im.height)*scale));
     const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
     const ctx=canvas.getContext('2d');
     if(!ctx){resolve(value);return}
     ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h);ctx.drawImage(im,0,0,w,h);
     const data=canvas.toDataURL('image/jpeg',quality);
     if(!data||data.length>=src.length){resolve(value);return}
     if(objectValue)resolve({...value,data,type:'image/jpeg',size:Math.round(data.length*0.75)});
     else resolve(data);
    }catch(err){console.warn('FIX549 photo compression',err);resolve(value)}
   };
   im.onerror=()=>resolve(value);
   im.src=src;
  });
 }
 async function compactRecords(rows,maxSide,quality){
  return Promise.all(rows.map(async row=>{
   const out={...row};
   for(const key of imageKeys)if(out[key])out[key]=await compressPhoto(out[key],maxSide,quality);
   return out;
  }));
 }
 window.fix432SaveSample=async function(){
  const pending=window._fxSamplePending;
  if(!pending)return appToast('پیش‌نمایش نمونه موجود نیست');
  const button=document.querySelector('#fxSamplePreview .fxSampleActions .save');
  if(button){button.disabled=true;button.textContent='در حال فشرده‌سازی عکس‌ها و ذخیره...'}
  try{
   const existing=typeof window.fix432S==='function'?window.fix432S():load('records:ثبت نمونه رگه');
   if(!Array.isArray(existing))throw new Error('فهرست نمونه‌های قبلی قابل خواندن نیست');
   if(existing.some(y=>y['کد نمونه']===pending['کد نمونه']))throw new Error('کد نمونه تکراری است؛ فرم را دوباره باز کنید');
   const base=[...existing.map(x=>({...x})),JSON.parse(JSON.stringify(pending))];
   let compact=await compactRecords(base,960,0.62);
   let serialized=JSON.stringify(compact);
   if(serialized.length>1500000){
    compact=await compactRecords(base,720,0.50);
    serialized=JSON.stringify(compact);
   }
   if(serialized.length>1500000){
    compact=await compactRecords(base,560,0.42);
    serialized=JSON.stringify(compact);
   }
   if(serialized.length>2200000)throw new Error('حجم اطلاعات نمونه‌ها هنوز زیاد است؛ عکس‌ها را کوچک‌تر انتخاب کنید.');
   try{
    localStorage.setItem('records:ثبت نمونه رگه',serialized);
   }catch(firstError){
    compact=await compactRecords(base,480,0.34);
    serialized=JSON.stringify(compact);
    localStorage.setItem('records:ثبت نمونه رگه',serialized);
   }
   window._fxSamplePending=null;
   appToast('نمونه ذخیره شد؛ عکس‌های این نمونه و نمونه‌های قبلی فشرده شدند.');
   samplePage();
  }catch(err){
   console.error('FIX549 sample storage failed',err);
   appToast('ذخیره نمونه انجام نشد: فضای ذخیره‌سازی برنامه پر است. سوابق قبلی حذف نشده‌اند؛ فضای خالی دستگاه را بررسی کنید.');
  }finally{
   if(button&&button.isConnected){button.disabled=false;button.textContent='تأیید و ذخیره نهایی'}
  }
 };
})();
"""

MARKER = "/* FIX549: robust selected Jalali leave weekday"
for path in TARGETS:
    source = path.read_text(encoding="utf-8")
    if MARKER in source:
        source = source[:source.index(MARKER)].rstrip() + "\n"
    source = source.rstrip() + "\n\n" + PATCH.strip() + "\n"
    path.write_text(source, encoding="utf-8")

hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS]
if len(set(hashes)) != 1:
    raise SystemExit("FIX549: patches.js runtime mirrors differ")
print("FIX549 applied: selected-date weekday field + compact all saved sample images before localStorage save")

# FIX558: repair the actual sampleForm submit path (the earlier preview helper is not used here).
import re
APP_TARGETS = [Path("app.js"), Path("WEB_VERSION/app.js"), Path("app/src/main/assets/www/app.js")]
for p in APP_TARGETS:
    if not p.is_file():
        raise SystemExit(f"FIX558 missing runtime app.js mirror: {p}")
    source = p.read_text(encoding="utf-8")
    marker = "/* FIX558: actual sampleForm submit path with correct image field names and safe compact storage. */"
    if marker in source:
        source = source[:source.index(marker)].rstrip() + "\n"
    pattern = r"sampleForm\\.onsubmit=async e=>\\{.*?\\}\\}function editSample\\(i\\)\\{"
    match = re.search(pattern, source, re.S)
    if not match:
        raise SystemExit(f"FIX558 cannot locate actual sample submit handler in {p}")
    replacement = r"""sampleForm.onsubmit=async e=>{
 e.preventDefault();
 const submit=sampleForm.querySelector('button.save');
 if(submit){submit.disabled=true;submit.textContent='در حال فشرده‌سازی و ذخیره...'}
 try{
  let r=await fileInputsToData(e.target);
  const code=String(r['کد نمونه']||'').trim();
  const normalizedCode='MB/'+code.replace(/^MB\\//i,'');
  if(!code)throw new Error('کد نمونه را وارد کنید.');
  if(records.some((x,i)=>i!==editIndex&&String(x['کد نمونه (پیشوند MB/)']||'').trim()===normalizedCode))
   throw new Error('این کد نمونه قبلاً ثبت شده است.');
  r['مختصات GPS']=(r['عرض جغرافیایی']||'')+', '+(r['طول جغرافیایی']||'');
  delete r['کد نمونه'];
  r['کد نمونه (پیشوند MB/)']=normalizedCode;
  r['تاریخ ثبت خودکار']=new Date().toLocaleDateString('fa-IR',{timeZone:'Asia/Tehran'});
  r['ساعت ثبت خودکار']=new Date().toLocaleTimeString('fa-IR',{timeZone:'Asia/Tehran'});
  if(editing){
   for(const [key,val] of Object.entries(editing)){
    if(val&&typeof val==='object'&&val.data&&!r[key])r[key]=val;
    if(name==='کارمندان'&&!Object.prototype.hasOwnProperty.call(r,key))r[key]=val;
   }
   r._date=editing._date||new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
  }else r._date=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
  const photoKeys=['عکس رگه','عکس برچسب','فایل جواب'];
  async function compact(value,maxSide,quality){
   if(!value||typeof value!=='object'||typeof value.data!=='string'||!value.data.startsWith('data:image/'))return value;
   return await new Promise(resolve=>{
    const im=new Image();
    im.onload=()=>{
     try{
      const scale=Math.min(1,maxSide/Math.max(im.naturalWidth||im.width,im.naturalHeight||im.height));
      const w=Math.max(1,Math.round((im.naturalWidth||im.width)*scale));
      const h=Math.max(1,Math.round((im.naturalHeight||im.height)*scale));
      const c=document.createElement('canvas');c.width=w;c.height=h;
      const ctx=c.getContext('2d');if(!ctx){resolve(value);return}
      ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h);ctx.drawImage(im,0,0,w,h);
      const data=c.toDataURL('image/jpeg',quality);
      resolve(data&&data.length<value.data.length?{...value,data,type:'image/jpeg',size:Math.round(data.length*.75)}:value);
     }catch(err){console.warn('FIX558 photo compact',err);resolve(value)}
    };
    im.onerror=()=>resolve(value);im.src=value.data;
   });
  }
  async function compactRows(rows,side,quality){
   const out=[];
   for(const old of rows){
    const row={...old};
    for(const key of photoKeys)if(row[key])row[key]=await compact(row[key],side,quality);
    out.push(row);
   }
   return out;
  }
  let candidate=records.map(x=>({...x}));
  if(editing)candidate[editIndex]=r;else candidate.unshift(r);
  candidate=await compactRows(candidate,1100,.66);
  let serialized=JSON.stringify(candidate);
  if(serialized.length>1900000){candidate=await compactRows(candidate,760,.48);serialized=JSON.stringify(candidate)}
  if(serialized.length>2600000){candidate=await compactRows(candidate,520,.36);serialized=JSON.stringify(candidate)}
  if(serialized.length>4500000)throw new Error('حجم فایل‌های نمونه‌ها بیش از ظرفیت ذخیره‌سازی برنامه است؛ فایل‌های غیرضروری را حذف یا کوچک کنید.');
  localStorage.setItem(k,serialized);
  appToast('نمونه با موفقیت ذخیره شد.');
  samplePage();
 }catch(err){
  console.error('FIX558 sample save',err);
  appToast(err?.message||'ذخیره نمونه ناموفق بود؛ فضای ذخیره‌سازی را بررسی کنید.');
 }finally{
  if(submit&&submit.isConnected){submit.disabled=false;submit.textContent=editing?'ذخیره ویرایش':'ثبت نمونه'}
 }
}function editSample(i){"""
    source = source[:match.start()] + replacement + source[match.end():]
    source = source.rstrip() + "\n\n" + marker + "\n"
    p.write_text(source, encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in APP_TARGETS}) != 1:
    raise SystemExit("FIX558 app.js runtime mirrors differ")
print("FIX558: actual sample form fields compressed and saved; old attachments preserved on edit.")
