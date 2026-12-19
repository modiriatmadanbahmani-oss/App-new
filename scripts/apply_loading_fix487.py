from pathlib import Path
import hashlib
root=Path(".")
js=[root/"app.js",root/"WEB_VERSION/app.js",root/"app/src/main/assets/www/app.js"]
ps=[root/"patches.js",root/"WEB_VERSION/patches.js",root/"app/src/main/assets/www/patches.js"]
old="""    const old=String(r['شماره پلاک']||'').trim().split(/\\s+/);
    const p=[r.plateLeft||old[0]||'',r.plateLetter||old[1]||'',r.plateMiddle||old[2]||'',r.plateRight||old[3]||''];"""
new="""    const rawPlate=String(r['شماره پلاک']||r.plate||'').trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/ایران|IRAN/gi,' ').replace(/[ـ–—-]/g,' ').replace(/\\s+/g,' ');
    const matchPlate=rawPlate.match(/(\\d{2})\\s*([^\\s\\d]+)\\s*(\\d{3})\\s*(\\d{2})/);
    const old=matchPlate?[matchPlate[1],matchPlate[2],matchPlate[3],matchPlate[4]]:rawPlate.split(/\\s+/);
    const p=[r.plateLeft||old[0]||'',r.plateLetter||old[1]||'',r.plateMiddle||old[2]||'',r.plateRight||old[3]||''];"""
for f in js:
 s=f.read_text(encoding="utf-8")
 if old not in s: raise SystemExit(f"{f}: plate parser anchor missing")
 f.write_text(s.replace(old,new,1),encoding="utf-8")
old_expr="esc(r['شماره پلاک']||[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].filter(Boolean).join(' '))"
new_expr="esc((()=>{const d=v=>String(v??'').replace(/[0-9]/g,n=>'۰۱۲۳۴۵۶۷۸۹'[+n]).replace(/[٠-٩]/g,n=>'۰۱۲۳۴۵۶۷۸۹'['٠١٢٣٤٥٦٧٨٩'.indexOf(n)]);let a=[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].map(v=>String(v??'').trim());if(!a.some(Boolean)){const z=String(r['شماره پلاک']||r.plate||'').replace(/ایران|IRAN/gi,' ').replace(/[ـ–—-]/g,' ').trim().match(/([0-9۰-۹٠-٩]{2})\\s*([^\\s\\d۰-۹٠-٩]+)\\s*([0-9۰-۹٠-٩]{3})\\s*([0-9۰-۹٠-٩]{2})/);if(z)a=[z[1],z[2],z[3],z[4]];}return a.every(Boolean)?'ایران '+d(a[0])+'ـ'+d(a[2])+a[1]+d(a[3]):(r['شماره پلاک']||'ثبت نشده')})())"
for f in ps:
 s=f.read_text(encoding="utf-8")
 if old_expr not in s: raise SystemExit(f"{f}: PDF plate anchor missing")
 s=s.replace(old_expr,new_expr,1)
 marker='''  window.onLoadingPreviewJpgSaved=function(id,ok,message){
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==="function"){
      delete waiters[id];
      resolve(!!ok);
    }
  };'''
 repl='''  window.onLoadingPreviewJpgSaved=function(id,ok,message){
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==="function"){delete waiters[id];resolve(!!ok,message||"");}
    if(!ok&&message&&typeof window.appToast==="function")window.appToast(message);
  };'''
 if marker not in s: raise SystemExit(f"{f}: gallery callback anchor missing")
 f.write_text(s.replace(marker,repl,1),encoding="utf-8")
for group in (js,ps):
 if len({hashlib.sha256(f.read_bytes()).hexdigest() for f in group})!=1: raise SystemExit("runtime mirrors diverged")
print("FIX487 verified: plate parsing, PDF plate label, JPG callback")

# FIX487 trigger: rebuild the signed Android release with the corrected runtime mirrors.
