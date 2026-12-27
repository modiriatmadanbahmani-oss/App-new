from pathlib import Path
import hashlib

TARGETS=[
 Path("patches.js"),
 Path("WEB_VERSION/patches.js"),
 Path("app/src/main/assets/www/patches.js"),
]
if any(not p.is_file() for p in TARGETS):
 raise SystemExit("FIX550: runtime patches.js mirror missing")

START="/* FIX549: robust selected Jalali leave weekday + compact all sample photos before localStorage save. */"
END="// Images are kept as JPEG data URLs in the existing record format so old previews,"
for p in TARGETS:
 s=p.read_text(encoding="utf-8")
 if START in s:
  a=s.index(START)
  b=s.find(END,a)
  if b<0: raise SystemExit("FIX550: could not isolate FIX549 duplicate leave observer")
  s=s[:a]+";(function fix549SampleStorageOnly(){\\n"+s[b:]
 # The remaining FIX548 implementation is the single active leave handler.
 if "FIX548: final driver leave UI correction" not in s:
  raise SystemExit("FIX550: expected stable FIX548 leave handler missing")
 if "FIX549: robust selected Jalali leave weekday" in s:
  raise SystemExit("FIX550: duplicate FIX549 leave block still present")
 marker="/* FIX550: duplicate FIX549 leave observer removed; one stable FIX548 handler retained. */"
 if marker not in s:s=s.rstrip()+"\n\n"+marker+"\n"
 p.write_text(s,encoding="utf-8")

hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}
if len(hashes)!=1: raise SystemExit("FIX550: runtime patches.js mirrors differ")
print("FIX550 applied: removed duplicate FIX549 leave listeners/MutationObserver; retained one FIX548 leave handler and sample photo storage code.")
