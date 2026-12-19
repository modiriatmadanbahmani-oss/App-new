#!/usr/bin/env python3
from pathlib import Path
import re, hashlib
root=Path(".")
app=root/"app/src/main/assets/www/app.js"
if not app.is_file(): raise SystemExit("FIX496 app.js missing")
s=app.read_text(encoding="utf-8")
marker="// FIX495: export the exact visible FIX372 A4 preview DOM"
if marker in s:
    marker_pos=s.index(marker)
    start=s.find("  window.makeLoadingPreviewImage = async function(record){",marker_pos)
    if start < 0: raise SystemExit("FIX496 cannot locate FIX495 override after its marker")
    end=s.index("  function showPreview(data,onSave,record){",start)
    s=s[:start]+s[end:]
if s.count("window.makeLoadingPreviewImage = async function") != 1:
    raise SystemExit("FIX496 expected exactly one original Canvas preview renderer")
renderer=s[s.index("window.makeLoadingPreviewImage = async function"):s.index("window.makeLoadingPreviewImage = async function")+300]
if "document.createElement('canvas')" not in renderer:
    raise SystemExit("FIX496 original Canvas renderer was not restored")
# Keep the preview DOM present while the renderer captures it, and close only after native save callback.
for p in [root/"app.js",root/"WEB_VERSION/app.js",root/"app/src/main/assets/www/app.js"]:
    if not p.is_file(): raise SystemExit("FIX496 app.js mirror missing: "+str(p))
    p.write_bytes(s.encode("utf-8"))
for p in [root/"persist.js",root/"WEB_VERSION/persist.js",root/"app/src/main/assets/www/persist.js"]:
    if not p.is_file(): raise SystemExit("FIX496 persist.js mirror missing: "+str(p))
    t=p.read_text(encoding="utf-8")
    t=re.sub(r"(app\.js\?v=)\d+",r"\g<1>496",t)
    t=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>496",t)
    p.write_text(t,encoding="utf-8")
for name in ["app.js","persist.js"]:
    paths=[root/name,root/"WEB_VERSION"/name,root/"app/src/main/assets/www"/name]
    if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})!=1:
        raise SystemExit("FIX496 runtime mirror mismatch: "+name)
print("FIX496 applied: removed the Android-WebView-incompatible SVG foreignObject override and restored the original Canvas JPG renderer; native gallery save callback is retained.")
