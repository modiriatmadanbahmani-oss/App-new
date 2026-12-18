from pathlib import Path
import hashlib

ROOT=Path(".")
MIRRORS=[ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]
start="  o.querySelector('.lp-save').onclick=()=>{"
end="\n  };\n }\n async function submit(ev){"
replacement=r"""  o.querySelector('.lp-save').onclick=async()=>{
   const button=o.querySelector('.lp-save');
   if(!r['امضاء راننده']||String(r['امضاء راننده']).length<1000){notify('امضای راننده ثبت نشده است؛ ویرایش کنید و امضا را وارد کنید');return}
   button.disabled=true;button.textContent='در حال ثبت اطلاعات…';
   let recordSaved=false;
   try{
    const raw=localStorage.getItem('records:ثبت بارگیری');
    let a=raw?JSON.parse(raw):[];
    if(!Array.isArray(a))throw Error('ساختار فهرست بارگیری معتبر نیست');
    if(index>=0){if(index>=a.length)throw Error('رکورد قبلی پیدا نشد؛ فهرست بارگیری تغییر کرده است');a[index]=r}
    else a.unshift(r);
    const serialized=JSON.stringify(a);
    if(!serialized||serialized.length<2)throw Error('آماده‌سازی اطلاعات برای ذخیره ناموفق بود');
    localStorage.setItem('records:ثبت بارگیری',serialized);
    const check=JSON.parse(localStorage.getItem('records:ثبت بارگیری')||'null');
    if(!Array.isArray(check)||check.length!==a.length)throw Error('تأیید ذخیره اطلاعات ناموفق بود');
    const saved=index>=0?check[index]:check[0];
    if(!saved||String(saved['نام راننده']||saved['نام و نام خانوادگی راننده']||'')!==String(r['نام راننده']||r['نام و نام خانوادگی راننده']||''))throw Error('اطلاعات ذخیره‌شده با فرم مطابقت ندارد');
    recordSaved=true;
   }catch(e){
    console.error('FIX481 loading record save failed',e);
    button.disabled=false;button.textContent='بله، ذخیره نهایی';
    notify('ذخیره اطلاعات بارگیری انجام نشد: '+(e&&e.message?e.message:'خطای نامشخص؛ فضای حافظه گوشی را بررسی کنید'));
    return;
   }
   try{if(typeof window.saveLoadingDriverProfile==='function')window.saveLoadingDriverProfile(r)}catch(e){console.warn('FIX481 driver profile save skipped',e)}
   savedRegistrationNodes=null;
   button.textContent='در حال ذخیره عکس پیش‌نمایش…';
   let gallerySaved=false,galleryMessage='';
   try{
    if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function')throw Error('ارتباط ذخیره عکس با اندروید برقرار نیست');
    if(typeof window.makeLoadingPreviewImage!=='function')throw Error('سازنده تصویر پیش‌نمایش در برنامه پیدا نشد');
    const dataUrl=await window.makeLoadingPreviewImage(r);
    const comma=typeof dataUrl==='string'?dataUrl.indexOf(','):-1;
    if(comma<0)throw Error('تولید تصویر پیش‌نمایش ناموفق بود');
    const base64=dataUrl.slice(comma+1);
    if(!base64||base64.length<100)throw Error('تصویر پیش‌نمایش خالی است');
    const requestId='fix481-loading-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
    gallerySaved=await new Promise((resolve,reject)=>{
      const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
      const timer=setTimeout(()=>{delete waiters[requestId];reject(Error('پاسخ ذخیره‌سازی گالری از گوشی دریافت نشد'))},30000);
      waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];resolve(!!ok)};
      try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId)}
      catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
    });
    if(!gallerySaved)throw Error('گوشی ذخیره عکس در گالری را تأیید نکرد');
   }catch(e){galleryMessage=e&&e.message?e.message:'خطای ذخیره عکس';console.error('FIX481 gallery export failed after record commit',e)}
   if(recordSaved){
    if(gallerySaved)notify('بارگیری ذخیره شد و عکس پیش‌نمایش نیز در پوشه Pictures/modiriat.madan قرار گرفت');
    else notify('اطلاعات بارگیری در برنامه ذخیره شد؛ اما عکس گالری ذخیره نشد: '+galleryMessage);
    if(window.openNewLoadingForm337)window.openNewLoadingForm337();else if(window.loadingManagementMenu)window.loadingManagementMenu();
   }
  };"""
for p in MIRRORS:
    s=p.read_text(encoding="utf-8")
    a=s.find(start)
    if a<0:
        if "FIX481 loading record save failed" in s: continue
        raise SystemExit(f"{p}: active FIX372 save handler not found")
    b=s.find(end,a)
    if b<0: raise SystemExit(f"{p}: active save handler end not found")
    s=s[:a]+replacement+s[b+len("\n  };"):]
    p.write_text(s,encoding="utf-8")
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS}
if len(hashes)!=1: raise SystemExit("FIX481 patches.js runtime mirrors diverged")
print("FIX481 applied to active FIX372 preview-save handler: verified local record commit, independent gallery export, explicit failure messages.")
