from pathlib import Path
import hashlib
ROOT=Path(".")
MIRRORS=[ROOT/"app.js",ROOT/"WEB_VERSION/app.js",ROOT/"app/src/main/assets/www/app.js"]
START="    overlay.querySelector('.lp-save').onclick=async()=>{"
END="    };"
REPL=r"""    overlay.querySelector('.lp-save').onclick=async()=>{
      const button=overlay.querySelector('.lp-save');
      button.disabled=true;button.textContent='در حال ثبت اطلاعات…';
      let committed=false;
      try{
        const result=onSave();
        committed=result!==false;
      }catch(e){console.error('FIX482 loading record commit failed',e);committed=false;}
      if(!committed){
        button.disabled=false;button.textContent='بله، ذخیره نهایی';
        appToast('ثبت اطلاعات بارگیری انجام نشد؛ دوباره تلاش کنید');
        return;
      }
      overlay.remove();
      appToast('اطلاعات بارگیری در برنامه ثبت شد');
      let gallerySaved=false;
      try{
        if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function')throw new Error('ارتباط ذخیره عکس با اندروید برقرار نیست');
        if(typeof window.makeLoadingPreviewImage!=='function')throw new Error('سازنده تصویر پیش‌نمایش موجود نیست');
        const dataUrl=await window.makeLoadingPreviewImage(record);
        const comma=dataUrl.indexOf(',');
        if(comma<0)throw new Error('ساخت تصویر پیش‌نمایش ناموفق بود');
        const base64=dataUrl.slice(comma+1);
        if(!base64||base64.length<100)throw new Error('تصویر پیش‌نمایش خالی است');
        const requestId='loading-preview-jpg-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        gallerySaved=await new Promise((resolve,reject)=>{
          window._mineJpgSaveWaiters=window._mineJpgSaveWaiters||{};
          const waiters=window._mineJpgSaveWaiters;
          const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('گوشی پاسخ ذخیره عکس را نداد'))},30000);
          waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];resolve(!!ok)};
          try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId);}
          catch(e){clearTimeout(timer);delete waiters[requestId];reject(e);}
        });
        if(!gallerySaved)throw new Error('گوشی ذخیره عکس در گالری را تأیید نکرد');
        appToast('عکس پیش‌نمایش در پوشه Pictures/modiriat.madan ذخیره شد');
      }catch(e){
        console.error('FIX482 gallery save failed after record commit',e);
        appToast('اطلاعات بارگیری ثبت شد؛ ذخیره عکس انجام نشد: '+(e&&e.message?e.message:'خطای نامشخص'));
      }
      if(typeof window.openNewLoadingForm337==='function')window.openNewLoadingForm337();
    };"""
for p in MIRRORS:
 s=p.read_text(encoding="utf-8")
 a=s.find(START)
 if a<0: 
  if "FIX482 loading record commit failed" in s: continue
  raise SystemExit(f"{p}: FIX480 active final-save handler not found")
 b=s.find(END,a)
 if b<0: raise SystemExit(f"{p}: final-save handler end not found")
 s=s[:a]+REPL+s[b+len(END):]
 p.write_text(s,encoding="utf-8")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS})!=1: raise SystemExit("FIX482 app.js mirrors diverged")
print("FIX482 applied to app.js runtime mirrors: commit record first, then export JPG independently; explicit error feedback.")
