from pathlib import Path
import hashlib

ROOT=Path(".")
MIRRORS=[ROOT/"app.js",ROOT/"WEB_VERSION/app.js",ROOT/"app/src/main/assets/www/app.js"]
old_call="""showPreview('',()=>{try{if(!r['امضاء راننده']||String(r['امضاء راننده']).length<1000){appToast('امضای راننده ثبت نشده است؛ برگشت بزنید و امضا را وارد کنید');return}const latest=load(key)||[];if(editing){latest[editIndex]=r}else latest.unshift(r);localStorage.setItem(key,JSON.stringify(latest));saveLoadingDriverProfile(r);appToast('بارگیری با موفقیت ذخیره شد');window.openNewLoadingForm337()}catch(err){appToast('ذخیره انجام نشد؛ فضای ذخیره‌سازی کافی نیست')}},r);"""
new_call="""showPreview('',()=>{try{if(!r['امضاء راننده']||String(r['امضاء راننده']).length<1000){appToast('امضای راننده ثبت نشده است؛ برگشت بزنید و امضا را وارد کنید');return false}const latest=load(key)||[];if(editing){latest[editIndex]=r}else latest.unshift(r);localStorage.setItem(key,JSON.stringify(latest));try{saveLoadingDriverProfile(r)}catch(profileError){console.warn('Driver profile was not updated',profileError)}return true}catch(err){console.error('Loading record commit failed',err);appToast('ثبت اطلاعات بارگیری انجام نشد؛ فضای ذخیره‌سازی گوشی را بررسی کنید');return false}},r);"""
handler_start="    overlay.querySelector('.lp-save').onclick=async()=>{"
handler_end="    };"
replacement="""    overlay.querySelector('.lp-save').onclick=async()=>{
      const button=overlay.querySelector('.lp-save');
      if(!rOrRecordSignature(record)){appToast('امضای راننده ثبت نشده است؛ ویرایش کنید و امضا را وارد کنید');return;}
      button.disabled=true;button.textContent='در حال ثبت اطلاعات بارگیری…';
      let committed=false;
      try{committed=onSave()!==false;}catch(e){console.error('Loading record commit failed',e);}
      if(!committed){
        button.disabled=false;button.textContent='بله، ذخیره نهایی';
        appToast('اطلاعات بارگیری ثبت نشد؛ فرم را بررسی کنید و دوباره تلاش کنید');
        return;
      }
      overlay.remove();
      appToast('اطلاعات بارگیری با موفقیت در برنامه ثبت شد');
      let gallerySaved=false;
      try{
        if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function')throw new Error('ارتباط ذخیره‌سازی گالری برقرار نیست');
        const dataUrl=await window.makeLoadingPreviewImage(record);
        const comma=dataUrl.indexOf(',');
        if(comma<0)throw new Error('ساخت تصویر پیش‌نمایش ناموفق بود');
        const base64=dataUrl.slice(comma+1);
        const requestId='loading-preview-jpg-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        gallerySaved=await new Promise(resolve=>{
          window._mineJpgSaveWaiters=window._mineJpgSaveWaiters||{};
          window._mineJpgSaveWaiters[requestId]=resolve;
          try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId);}
          catch(e){delete window._mineJpgSaveWaiters[requestId];resolve(false);return;}
          setTimeout(()=>{
            if(window._mineJpgSaveWaiters&&window._mineJpgSaveWaiters[requestId]){
              delete window._mineJpgSaveWaiters[requestId];resolve(false);
            }
          },60000);
        });
        if(!gallerySaved)throw new Error('گوشی ذخیره تصویر در گالری را تأیید نکرد');
        appToast('عکس پیش‌نمایش نیز در پوشه Pictures/modiriat.madan ذخیره شد');
      }catch(e){
        console.error('Gallery image save failed after record commit',e);
        appToast('اطلاعات بارگیری ثبت شد؛ اما ذخیره عکس در گالری ناموفق بود. اطلاعات ثبت‌شده باقی مانده است.');
      }
      if(typeof window.openNewLoadingForm337==='function')window.openNewLoadingForm337();
    };"""
# Signature helper local to this handler, avoids changing global behavior.
replacement=replacement.replace("if(!rOrRecordSignature(record))","if(!record||!record['امضاء راننده']||String(record['امضاء راننده']).length<1000)")
for p in MIRRORS:
    s=p.read_text(encoding="utf-8")
    if old_call in s:
        s=s.replace(old_call,new_call,1)
    elif "return true}catch(err){console.error('Loading record commit failed'" not in s:
        raise SystemExit(f"{p}: record commit callback anchor missing")
    a=s.find(handler_start)
    if a<0: raise SystemExit(f"{p}: final save handler missing")
    b=s.find(handler_end,a)
    if b<0: raise SystemExit(f"{p}: final save handler end missing")
    s=s[:a]+replacement+s[b+len(handler_end):]
    p.write_text(s,encoding="utf-8")
hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS}
if len(hashes)!=1: raise SystemExit("FIX480 runtime mirrors diverged")
print("FIX480 applied: commit loading record independently before gallery export; gallery failure no longer cancels or hides the saved record.")
