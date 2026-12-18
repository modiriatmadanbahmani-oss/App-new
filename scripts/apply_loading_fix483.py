from pathlib import Path
import hashlib, re

ROOT=Path(".")
PATCHES=[ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]
PERSIST=[ROOT/"persist.js",ROOT/"WEB_VERSION/persist.js",ROOT/"app/src/main/assets/www/persist.js"]
SW=[ROOT/"sw.js",ROOT/"WEB_VERSION/sw.js",ROOT/"app/src/main/assets/www/sw.js"]

INJECT=r"""
  // FIX483: ensure coordinates are visible in the on-screen confirmation preview too.
  (function(){
    const details=o.querySelector('.lp-details');
    if(!details||details.querySelector('.fix483-gps-field'))return;
    let lat=String(r['عرض جغرافیایی GPS']||'').trim();
    let lon=String(r['طول جغرافیایی GPS']||'').trim();
    const combined=String(r['GPS محل بارگیری']||'').trim();
    if((!lat||!lon)&&combined){
      const pair=combined.split(/[,،؛\\s]+/).filter(Boolean);
      if(!lat&&pair[0])lat=pair[0];
      if(!lon&&pair[1])lon=pair[1];
    }
    const field=document.createElement('div');field.className='lp-field fix483-gps-field';
    const label=document.createElement('b');label.textContent='مختصات جغرافیایی محل بارگیری (عرض، طول)';
    const value=document.createElement('span');value.textContent=lat&&lon?(lat+' ، '+lon):(combined||'ثبت نشده');
    value.setAttribute('dir','ltr');value.style.cssText='direction:ltr!important;unicode-bidi:isolate!important;text-align:left!important;font-family:Arial,Tahoma,sans-serif!important;overflow-wrap:anywhere';
    field.append(label,value);field.style.cssText='grid-column:1/-1!important;display:flex!important;justify-content:space-between!important;gap:8px!important;align-items:center!important';
    details.appendChild(field);
  })();

  // FIX483: standalone JPG export button; it never saves or changes the loading record.
  (function(){
    const toolbar=o.querySelector('.lp-toolbar');
    if(!toolbar||o.querySelector('.lp-save-jpg'))return;
    const jpg=document.createElement('button');
    jpg.type='button';jpg.className='lp-save-jpg';
    jpg.textContent='ذخیره عکس JPG';
    jpg.style.cssText='background:#176b48;color:#fff;border:0;border-radius:9px;padding:10px 13px;margin:4px;font: bold 13px Tahoma;cursor:pointer;min-height:42px';
    const finalButton=o.querySelector('.lp-save');
    toolbar.insertBefore(jpg,finalButton||null);
    jpg.addEventListener('click',async()=>{
      if(jpg.disabled)return;
      jpg.disabled=true;jpg.textContent='در حال ساخت JPG…';
      try{
        if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function')
          throw new Error('ارتباط ذخیره عکس با گالری اندروید برقرار نیست');
        if(typeof window.makeLoadingPreviewImage!=='function')
          throw new Error('سازنده تصویر پیش‌نمایش در برنامه پیدا نشد');
        const dataUrl=await window.makeLoadingPreviewImage(r);
        const comma=typeof dataUrl==='string'?dataUrl.indexOf(','):-1;
        if(comma<0)throw new Error('ساخت تصویر پیش‌نمایش ناموفق بود');
        const base64=dataUrl.slice(comma+1);
        if(!base64||base64.length<100)throw new Error('تصویر پیش‌نمایش خالی است');
        const requestId='loading-preview-independent-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        const saved=await new Promise((resolve,reject)=>{
          const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
          const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('پاسخ گوشی برای ذخیره عکس دریافت نشد'))},30000);
          waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];resolve(!!ok)};
          try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId)}
          catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
        });
        if(!saved)throw new Error('ذخیره عکس در گالری تأیید نشد');
        if(typeof notify==='function')notify('عکس JPG پیش‌نمایش در گالری، پوشه Pictures/modiriat.madan ذخیره شد');
        else if(typeof appToast==='function')appToast('عکس JPG در گالری ذخیره شد');
      }catch(e){
        console.error('FIX483 independent JPG export failed',e);
        if(typeof notify==='function')notify('ذخیره عکس انجام نشد: '+(e&&e.message?e.message:'خطای نامشخص'));
        else if(typeof appToast==='function')appToast('ذخیره عکس انجام نشد: '+(e&&e.message?e.message:'خطای نامشخص'));
      }finally{
        jpg.disabled=false;jpg.textContent='ذخیره عکس JPG';
      }
    });
  })();
"""
for p in PATCHES:
    s=p.read_text(encoding="utf-8")
    if "FIX483: standalone JPG export button" not in s:
        anchor="  o.querySelector('.lp-save').onclick=async()=>{"
        n=s.count(anchor)
        if n!=1: raise SystemExit(f"{p}: active loading preview save anchor count {n}; refusing unsafe patch")
        s=s.replace(anchor,INJECT+"\n"+anchor,1)
    p.write_text(s,encoding="utf-8")

# Bust the installed WebView/service-worker cache so the new preview action is loaded.
for p in PERSIST:
    s=p.read_text(encoding="utf-8")
    s=re.sub(r"(app\.js\?v=)\d+",r"\g<1>483",s)
    s=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>483",s)
    p.write_text(s,encoding="utf-8")
for p in SW:
    s=p.read_text(encoding="utf-8")
    s=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix483-loading-preview-jpg';", s, count=1)
    if "mineapp-fix483-loading-preview-jpg" not in s:
        raise SystemExit(f"{p}: service-worker cache key not found")
    p.write_text(s,encoding="utf-8")

for group,label in [(PATCHES,"patches.js"),(PERSIST,"persist.js"),(SW,"sw.js")]:
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes)!=1: raise SystemExit(f"FIX483 {label} runtime mirrors diverged")
print("FIX483 applied: standalone JPG button added beside final-save action; exports the current preview to Android gallery without committing or modifying the record; cache version bumped.")
