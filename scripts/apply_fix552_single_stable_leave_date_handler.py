from pathlib import Path
import hashlib

TARGETS=[
 Path("patches.js"),
 Path("WEB_VERSION/patches.js"),
 Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
 raise SystemExit("FIX556: runtime patches.js mirror missing")

BAD_MARKERS=[
 "/* FIX552: resolve the real driver work form",
 "/* FIX552: one stable leave checkbox handler",
]
SAFE_MARKER="/* FIX548: final driver leave UI correction"
FIX556="/* FIX556: removed FIX552 broad selector; FIX548 writes only textarea[name=مرخصی]. */"

for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 for marker in BAD_MARKERS:
  if marker in s:
   s=s[:s.index(marker)].rstrip()+"\n"
 if SAFE_MARKER not in s:
  raise SystemExit("FIX556: established FIX548 scoped leave handler missing")
 if "FIX552: resolve the real driver work form" in s:
  raise SystemExit("FIX556: unsafe broad leave selector remains")
 if FIX556 not in s:
  s=s.rstrip()+"\n\n"+FIX556+"\n"
 p.write_text(s,encoding="utf-8")

if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS})!=1:
 raise SystemExit("FIX556: runtime patches.js mirrors differ")
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if "textarea[name=\"مرخصی\"]" not in s:
  raise SystemExit("FIX556: scoped leave textarea selector missing")
 if "parentElement?.innerText" in s[s.rfind(FIX556):]:
  raise SystemExit("FIX556: broad ancestor selector detected")
print("FIX556 applied: removed recursive broad field mutation; preserved the single scoped FIX548 leave textarea handler.")
