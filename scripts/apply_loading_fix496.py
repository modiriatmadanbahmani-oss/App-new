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
    # The source ZIP may already contain an older FIX495 marker. Locate the
    # actual override by its assignment, regardless of parameter spelling.
    start=s.find("window.makeLoadingPreviewImage",marker_pos)
    if start >= 0:
        end=s.find("function showPreview(data,onSave,record)",start)
        if end < 0: raise SystemExit("FIX496 cannot locate end of FIX495 preview override")
        line_start=s.rfind("\\n",marker_pos,start)+1
        s=s[:line_start]+s[end-2:]
# There must be exactly one renderer, and its complete body must use Canvas.
assignments=[m.start() for m in re.finditer(r"window\\.makeLoadingPreviewImage\\s*=\\s*async\\s+function",s)]
if len(assignments) != 1:
    raise SystemExit("FIX496 expected exactly one Canvas preview renderer; found "+str(len(assignments)))
body_start=assignments[0]
body_end=s.find("function showPreview(data,onSave,record)",body_start)
if body_end < 0: raise SystemExit("FIX496 could not verify preview renderer boundary")
renderer=s[body_start:body_end]
if "document.createElement('canvas')" not in renderer or "foreignObject" in renderer:
    raise SystemExit("FIX496 original Android-compatible Canvas renderer was not restored")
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
