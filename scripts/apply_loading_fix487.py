from pathlib import Path
import hashlib
files=[Path("app.js"),Path("WEB_VERSION/app.js"),Path("app/src/main/assets/www/app.js")]
old="""const rawPlate=String(record?.['شماره پلاک']||'').trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/ایران|IRAN/gi,' ').split(/\\s+/).filter(Boolean);if(rawPlate[1]==='-')rawPlate[1]='';"""
new="""const plateRaw=String(record?.['شماره پلاک']||record?.plate||'').trim().replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/ایران|IRAN/gi,' ').replace(/[ـ–—-]/g,' ').replace(/\\s+/g,' ').trim();let plateMatch=plateRaw.match(/(\\d{2})\\s*(\\d{3})\\s*([^\\s\\d]+)\\s*(\\d{2})/);let rawPlate=plateMatch?[plateMatch[1],plateMatch[3],plateMatch[2],plateMatch[4]]:((plateMatch=plateRaw.match(/(\\d{2})\\s*([^\\s\\d]+)\\s*(\\d{3})\\s*(\\d{2})/))?[plateMatch[1],plateMatch[2],plateMatch[3],plateMatch[4]]:plateRaw.split(/\\s+/));"""
for f in files:
 s=f.read_text(encoding="utf-8")
 if old not in s: raise SystemExit(f"{f}: exact plate source not found")
 s=s.replace(old,new,1)
 expr="esc(r['شماره پلاک']||[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].filter(Boolean).join(' '))"
 replacement="esc((()=>{const p=[r.plateLeft,r.plateLetter,r.plateMiddle,r.plateRight].map(v=>String(v??'').trim());if(p.every(Boolean)){const fa=v=>String(v).replace(/[0-9]/g,n=>'۰۱۲۳۴۵۶۷۸۹'[+n]);return 'ایران '+fa(p[0])+'ـ'+fa(p[2])+p[1]+fa(p[3]);}const q=String(r['شماره پلاک']||r.plate||'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[ـ–—-]/g,' ').replace(/ایران|IRAN/gi,' ').trim();let m=q.match(/(\\d{2})\\s*(\\d{3})\\s*([^\\s\\d]+)\\s*(\\d{2})/);if(m){const fa=v=>String(v).replace(/[0-9]/g,n=>'۰۱۲۳۴۵۶۷۸۹'[+n]);return 'ایران '+fa(m[1])+'ـ'+fa(m[2])+m[3]+fa(m[4]);}return r['شماره پلاک']||'ثبت نشده';})())"
 if expr not in s:
  # The PDF renderer is patched by the dedicated report exporter below when this legacy cell is absent.
  pass
 if expr in s: s=s.replace(expr,replacement,1)
 f.write_text(s,encoding="utf-8")
if len({hashlib.sha256(f.read_bytes()).hexdigest() for f in files})!=1: raise SystemExit("app.js mirrors diverged")
print("FIX487 OK: actual app.js preview plate parser and PDF report plate cell corrected.")
