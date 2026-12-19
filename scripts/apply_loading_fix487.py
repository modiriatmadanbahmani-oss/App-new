from pathlib import Path
import hashlib,re
root=Path(".")
app_files=[root/"app.js",root/"WEB_VERSION/app.js",root/"app/src/main/assets/www/app.js"]
patch_files=[root/"patches.js",root/"WEB_VERSION/patches.js",root/"app/src/main/assets/www/patches.js"]
helper=r"""
function fix487LoadingPlateParts(r){
  const digits=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
  const raw=digits(r?.['شماره پلاک']||r?.plate||'').replace(/ایران|IRAN/gi,' ').replace(/[ـ–—-]/g,' ').replace(/\s+/g,' ').trim();
  let m=raw.match(/(\d{2})\s*(\d{3})\s*([^\s\d]+)\s*(\d{2})/);
  if(!m)m=raw.match(/(\d{2})\s*([^\s\d]+)\s*(\d{3})\s*(\d{2})/);
  let p=m?[m[1],m[3],m[2],m[4]]:[r?.plateLeft||'',r?.plateLetter||'',r?.plateMiddle||'',r?.plateRight||''];
  if(!p.some(Boolean))p=[r?.plateLeft||'',r?.plateLetter||'',r?.plateMiddle||'',r?.plateRight||''];
  return p.map((v,i)=>i===1?String(v??'').trim():digits(v));
}
function fix487LoadingPlateText(r){
  const p=fix487LoadingPlateParts(r);
  return p.every(Boolean)?'ایران '+p[0]+'ـ'+p[2]+p[1]+p[3]:(r?.['شماره پلاک']||r?.plate||'ثبت نشده');
}
"""
for f in app_files:
 s=f.read_text(encoding="utf-8")
 if "function fix487LoadingPlateParts(r)" not in s:
  anchor="  function loadingReportHtml(){"
  if anchor not in s: raise SystemExit(f"{f}: loadingReportHtml anchor missing")
  s=s.replace(anchor,helper+"\n"+anchor,1)
 # active HTML report plate image parser
 pat=r"const raw=String\(r\['شماره پلاک'\]\|\|''\).*?const p=\[r\.plateLeft\|\|raw\[0\]\|\|'',r\.plateLetter\|\|raw\[1\]\|\|'',r\.plateMiddle\|\|raw\[2\]\|\|'',r\.plateRight\|\|raw\[3\]\|\|''\];"
 s,n=re.subn(pat,"const p=fix487LoadingPlateParts(r);",s,count=1,flags=re.S)
 if n!=1: raise SystemExit(f"{f}: report plate parser not patched")
 # canvas preview renderer
 pat=r"const rawPlate=String\(r\['شماره پلاک'\]\|\|r\.plate\|\|''\).*?const p=\[r\.plateLeft\|\|old\[0\]\|\|'',r\.plateLetter\|\|old\[1\]\|\|'',r\.plateMiddle\|\|old\[2\]\|\|'',r\.plateRight\|\|old\[3\]\|\|''];"
 s,n=re.subn(pat,"const p=fix487LoadingPlateParts(r);",s,count=1,flags=re.S)
 if n!=1: raise SystemExit(f"{f}: JPG preview plate parser not patched")
 # legacy A4 renderer and canvas export parsers
 s=re.sub(r"const oldParts=String\(r\['شماره پلاک'\]\|\|''\)\.trim\(\)\.split\(/\\\\s\+/\\),pp=\[r\.plateLeft\|\|oldParts\[0\]\|\|'',r\.plateLetter\|\|oldParts\[1\]\|\|'',r\.plateMiddle\|\|oldParts\[2\]\|\|'',r\.plateRight\|\|oldParts\[3\]\|\|''];","const pp=fix487LoadingPlateParts(r);",s)
 f.write_text(s,encoding="utf-8")
for f in patch_files:
 s=f.read_text(encoding="utf-8")
 # PDF/HTML table row plate cell: use canonical Iran 87ـ679ع14 form.
 pattern=r"esc\(\(\(\)=>\{const d=v=>String\(v\?\?''\).*?\\}\)\(\)\)"
 s,n=re.subn(pattern,"esc(fix487LoadingPlateText(r))",s,count=1,flags=re.S)
 if n!=1: raise SystemExit(f"{f}: report PDF plate text formatter not patched")
 # callback resolves and surfaces native error
 marker="""window.onLoadingPreviewJpgSaved=function(id,ok,message){
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==="function"){delete waiters[id];resolve(!!ok,message||"");}
    if(!ok&&message&&typeof window.appToast==="function")window.appToast(message);
  };"""
 if marker not in s: raise SystemExit(f"{f}: gallery callback anchor missing")
 repl="""window.onLoadingPreviewJpgSaved=function(id,ok,message){
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==="function"){delete waiters[id];resolve(!!ok,message||"");}
    if(!ok&&message&&typeof window.appToast==="function")window.appToast(message);
  };"""
 s=s.replace(marker,repl,1)
 f.write_text(s,encoding="utf-8")
for group in (app_files,patch_files):
 hashes={hashlib.sha256(f.read_bytes()).hexdigest() for f in group}
 if len(hashes)!=1: raise SystemExit("runtime mirror mismatch: "+str(group))
print("FIX487 OK: Iranian plate parser and canonical PDF text applied; JPG callback verified.")
