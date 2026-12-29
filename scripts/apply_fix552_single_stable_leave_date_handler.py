from pathlib import Path
import hashlib

TARGETS=[
 Path("patches.js"),
 Path("WEB_VERSION/patches.js"),
 Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
 raise SystemExit("FIX556: runtime patches.js mirror missing")

BAD_MARKERS=[
 "/* FIX552: resolve the real driver work form",
 "/* FIX552: one stable leave checkbox handler",
]
SAFE_MARKER="/* FIX548: final driver leave UI correction"
FIX556="/* FIX556: removed FIX552 broad selector; FIX548 writes only textarea[name=مرخصی]. */"

for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 for marker in BAD_MARKERS:
  if marker in s:
   s=s[:s.index(marker)].rstrip()+"\n"
 if SAFE_MARKER not in s:
  raise SystemExit("FIX556: established FIX548 scoped leave handler missing")
 if "FIX552: resolve the real driver work form" in s:
  raise SystemExit("FIX556: unsafe broad leave selector remains")
 if FIX556 not in s:
  s=s.rstrip()+"\n\n"+FIX556+"\n"
 p.write_text(s,encoding="utf-8")

if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX556: runtime patches.js mirrors differ")
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if "textarea[name=\"مرخصی\"]" not in s:
  raise SystemExit("FIX556: scoped leave textarea selector missing")
 if "parentElement?.innerText" in s[s.rfind(FIX556):]:
  raise SystemExit("FIX556: broad ancestor selector detected")
print("FIX556 applied: removed recursive broad field mutation; preserved the single scoped FIX548 leave textarea handler.")

# FIX558: append the active sample-save override after FIX556 without deleting FIX550/FIX551 markers.
SAMPLE_PATCH = r"""
/* FIX558: active FIX432 sample preview save; compress the real attachment fields before atomic storage. */
(function fix558ActiveSampleSave(){
 const keys=['عکس نمونه رگه','عکس پاکت ارسالی'];
 async function compact(value,side,quality){
  if(!value||typeof value!=='object'||typeof value.data!=='string'||!value.data.startsWith('data:image/'))return value;
  return await new Promise(resolve=>{
   const im=new Image();
   im.onload=()=>{
    try{
     const scale=Math.min(1,side/Math.max(im.naturalWidth||im.width,im.naturalHeight||im.height));
     const w=Math.max(1,Math.round((im.naturalWidth||im.width)*scale));
     const h=Math.max(1,Math.round((im.naturalHeight||im.height)*scale));
     const c=document.createElement('canvas');c.width=w;c.height=h;
     const ctx=c.getContext('2d');if(!ctx){resolve(value);return}
     ctx.fillStyle='#fff';ctx.fillRect(0,0,w,h);ctx.drawImage(im,0,0,w,h);
     const data=c.toDataURL('image/jpeg',quality);
     resolve(data&&data.length<value.data.length?{...value,data,type:'image/jpeg',size:Math.round(data.length*.75)}:value);
    }catch(err){console.warn('FIX558 compact image',err);resolve(value)}
   };
   im.onerror=()=>resolve(value);im.src=value.data;
  });
 }
 async function compactRows(rows,side,quality){
  const out=[];
  for(const item of rows){
   const row={...item};
   for(const key of keys)if(row[key])row[key]=await compact(row[key],side,quality);
   out.push(row);
  }
  return out;
 }
 window.fix432SaveSample=async function(){
  const pending=window._fxSamplePending;
  if(!pending)return appToast('پیش‌نمایش نمونه موجود نیست');
  const button=document.querySelector('#fxSamplePreview .fxSampleActions .save');
  if(button){button.disabled=true;button.textContent='در حال فشرده‌سازی و ذخیره...'}
  try{
   const key='records:ثبت نمونه رگه';
   let existing=load(key);
   if(!Array.isArray(existing))throw new Error('فهرست نمونه‌های قبلی قابل خواندن نیست');
   const code=String(pending['کد نمونه']||'').trim();
   if(!code)throw new Error('کد نمونه نامعتبر است؛ فرم را دوباره تکمیل کنید.');
   if(existing.some(row=>String(row['کد نمونه']||String(row['کد نمونه (پیشوند MB/)']||'').replace(/^MB\//,''))===code))
    throw new Error('این کد نمونه قبلاً ثبت شده است.');
   const rows=[pending,...existing];
   let compacted=await compactRows(rows,1000,.64);
   let data=JSON.stringify(compacted);
   if(data.length>2600000){compacted=await compactRows(compacted,760,.48);data=JSON.stringify(compacted)}
   if(data.length>3600000){compacted=await compactRows(compacted,520,.36);data=JSON.stringify(compacted)}
   if(data.length>4700000)throw new Error('حجم پیوست‌های نمونه‌ها از ظرفیت ذخیره‌سازی بیشتر است؛ عکس‌ها را کوچک‌تر کنید.');
   localStorage.setItem(key,data);
   window._fxSamplePending=null;
   appToast('نمونه با موفقیت ذخیره شد.');
   samplePage();
  }catch(err){
   console.error('FIX558 active sample save failed',err);
   appToast(err?.message||'ذخیره نمونه ناموفق بود؛ فضای ذخیره‌سازی را بررسی کنید.');
  }finally{
   if(button&&button.isConnected){button.disabled=false;button.textContent='تأیید و ذخیره نهایی'}
  }
 };
})();
"""
for p in TARGETS:
    source=p.read_text(encoding="utf-8")
    marker="/* FIX558: active FIX432 sample preview save;"
    if marker in source:
        source=source[:source.index(marker)].rstrip()+"\\n"
    source=source.rstrip()+"\\n\\n"+SAMPLE_PATCH.strip()+"\\n"
    p.write_text(source,encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
    raise SystemExit("FIX558 patches.js mirrors differ")
print("FIX558 applied after FIX556; FIX550/FIX551 leave safeguards remain intact.")
