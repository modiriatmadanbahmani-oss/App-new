from pathlib import Path
import hashlib
R=Path("."); A=R/"app/src/main/assets/www"; P=A/"patches.js"
if not P.is_file(): raise SystemExit("FIX521: patches.js missing")
p=P.read_text(encoding="utf-8")
old="new MutationObserver(()=>{removeObsoleteReportOption();if(document.getElementById('dwReportDriver'))fillReportDriverSelect()})"
new="new MutationObserver(()=>{removeObsoleteReportOption()})"
if old in p:
 p=p.replace(old,new,1)
elif new not in p:
 raise SystemExit("FIX521: expected FIX520 observer callback not found")
# FIX520 already guards select.innerHTML against identical option lists. The global observer
# must not rescan all persisted machine records on every DOM mutation.
if "FIX521: avoid repeated driver-directory scans from global MutationObserver" not in p:
 p=p.replace("/* FIX520: populate periodic driver selector", "/* FIX521: avoid repeated driver-directory scans from global MutationObserver. */\n/* FIX520: populate periodic driver selector",1)
P.write_text(p,encoding="utf-8")
for dest in (R/"patches.js",R/"WEB_VERSION/patches.js"): dest.write_bytes(P.read_bytes())
for n in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 copies=[R/n,R/"WEB_VERSION"/n,A/n]
 if any(not x.is_file() for x in copies) or len({hashlib.sha256(x.read_bytes()).hexdigest() for x in copies})!=1: raise SystemExit("FIX521 runtime mirror mismatch: "+n)
if old in p or new not in p: raise SystemExit("FIX521 observer audit failed")
if "select.dataset.fix520Options===html" not in p: raise SystemExit("FIX521 select guard missing")
print("FIX521 OK: periodic report selector populated only by report-page entry hook; global DOM observer no longer repeatedly scans persisted driver records; select HTML rewrite remains guarded; mirrors identical.")
