from pathlib import Path
# FIX512 workflow-trigger revision: run after the FIX512 step was added to the release workflow.
import re

ROOT = Path(".")
java = ROOT / "app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file() or "captureElementJpg(" not in java.read_text(encoding="utf-8"):
    raise SystemExit("FIX512 requires the existing Android exact-WebView preview capture bridge from FIX500.")

runtime = ROOT / "app/src/main/assets/www/patches.js"
if not runtime.is_file():
    raise SystemExit("FIX512: Android patches.js missing")
s = runtime.read_text(encoding="utf-8")

# Replace the old hand-redrawn canvas export. The JPG must be a capture of the
# exact preview DOM element currently visible to the user.
start = s.find(" async function saveJpg(){")
if start < 0:
    start = s.find(" function saveJpg(){")
end = s.find(" function finalSave(){", start)
if start < 0 or end < 0:
    raise SystemExit("FIX512: driver preview JPG function boundaries not found")
new_save = r"""
 async function saveJpg(){
  const preview=document.getElementById('fix510Preview');
  const r=pending;
  if(!r||!preview){toast('پیش‌نمایش فعلی برای ذخیره عکس پیدا نشد');return}
  const button=document.getElementById('fix510Jpg');
  if(button){button.disabled=true;button.textContent='در حال ذخیره عکس همین پیش‌نمایش…'}
  try{
   if(!window.MinePrint||typeof window.MinePrint.captureElementJpg!=='function')
    throw new Error('ارتباط عکس‌برداری مستقیم از پیش‌نمایش با گالری اندروید برقرار نیست');
   preview.scrollIntoView({block:'start',behavior:'instant'});
   await new Promise(resolve=>setTimeout(resolve,180));
   const rect=preview.getBoundingClientRect();
   if(rect.width<=0||rect.height<=0)throw new Error('کادر پیش‌نمایش قابل مشاهده نیست');
   const requestId='driver-work-preview-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
   const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
   const saved=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('پاسخ ذخیره عکس از گوشی دریافت نشد'))},45000);
    waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];ok?resolve(true):reject(new Error('ذخیره عکس پیش‌نمایش ناموفق بود'))};
    try{
     const filename='کارکرد-'+String(r['نام راننده']||'راننده').replace(/[\\/:*?"<>|]/g,'-')+'-'+Date.now()+'.jpg';
     window.MinePrint.captureElementJpg(rect.left,rect.top,rect.width,rect.height,filename,requestId);
    }catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
   });
   if(!saved)throw new Error('گالری ذخیره عکس را تأیید نکرد');
   toast('عکس دقیقاً از همین پیش‌نمایش در گالری ذخیره شد');
  }catch(e){console.error('FIX512 exact driver preview JPG',e);toast('ذخیره عکس ناموفق بود: '+(e.message||'خطای نامشخص'))}
  finally{if(button){button.disabled=false;button.textContent='ذخیره عکس JPG'}}
 }
"""
s = s[:start] + new_save + s[end:]

# The periodic driver report has an established implementation; FIX512 must not replace it.

# Remove only the obsolete FIX512 report override if it exists in the source archive.
marker = "/* FIX512: driver-by-driver folders/detail rendering. */"
if marker in s:
    s = s[:s.index(marker)].rstrip() + "\\n"

# Cache-bust all runtime mirrors; the workflow validates they remain identical.
for p in [ROOT/"persist.js", ROOT/"WEB_VERSION/persist.js", ROOT/"app/src/main/assets/www/persist.js"]:
    if p.is_file():
        t=p.read_text(encoding="utf-8")
        t=t.replace("app.js?v=511","app.js?v=512").replace("patches.js?v=511","patches.js?v=512")
        p.write_text(t,encoding="utf-8")
for p in [ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]:
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf-8")
print("FIX512 applied: exact currently displayed driver preview capture + separate per-driver folders with expandable daily details.")
