from pathlib import Path
import hashlib

TARGETS=[
 Path("patches.js"),
 Path("WEB_VERSION/patches.js"),
 Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
 raise SystemExit("FIX551: runtime patches.js mirror missing")

START=" function formOf(el){return el?.closest?.('#workForm')||document.getElementById('workForm')}"
END=" function normalizeSearchDate(el){"
MARK="/* FIX551: FIX548 is the sole driver leave UI listener and save handler. */"
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if START in s:
  a=s.index(START)
  b=s.find(END,a)
  if b<0: raise SystemExit("FIX551: could not isolate duplicate FIX544 leave listeners")
  s=s[:a]+s[b:]
 if "FIX548: final driver leave UI correction" not in s:
  raise SystemExit("FIX551: final FIX548 leave handler missing")
 if "FIX551:" not in s:s=s.rstrip()+"\n\n"+MARK+"\n"
 p.write_text(s,encoding="utf-8")

if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX551: runtime patches.js mirrors differ")
print("FIX551 applied: removed duplicate FIX544 leave listeners/save override; FIX548 is the sole leave handler. Date-search normalization retained.")
