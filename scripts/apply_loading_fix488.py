from pathlib import Path
import hashlib

root=Path(".")
java=root/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file():
    raise SystemExit("MainActivity.java not found; refusing incomplete PDF repair")
s=java.read_text(encoding="utf-8")

# The shareable PDF renderer was using A4 landscape dimensions. Render A4 portrait
# while keeping the WebView's CSS width in the corresponding 794 px coordinate space.
old="final int pageWidth=842,pageHeight=595,renderWidth=1123;"
new="final int pageWidth=595,pageHeight=842,renderWidth=794;"
if old in s:
    s=s.replace(old,new,1)
elif new not in s:
    raise SystemExit("PDF page-size anchor not found; refusing unsafe edit")

# Reassert both JavaScript callback names used by the preview JPG export. The
# Android bridge sends both callbacks; both resolve the same pending request safely.
patches=root/"patches.js"
if not patches.is_file():
    raise SystemExit("patches.js not found")
p=patches.read_text(encoding="utf-8")
marker="/* FIX488: reliable preview JPG completion callback and A4 portrait PDF export. */"
if marker not in p:
    p += r"""

/* FIX488: reliable preview JPG completion callback and A4 portrait PDF export. */
(function fix488PreviewGalleryCallback(){
  if(window.__fix488PreviewGalleryCallback)return;
  window.__fix488PreviewGalleryCallback=true;
  const settle=(id,ok,message)=>{
    const waiters=window._mineJpgSaveWaiters;
    const resolve=waiters&&waiters[id];
    if(typeof resolve==='function'){
      delete waiters[id];
      resolve(!!ok);
    }
    if(!ok&&message&&typeof appToast==='function')appToast(String(message));
  };
  window.onLoadingPreviewJpgSaved=settle;
  window.onMineJpgSaveResult=settle;
})();
"""
java.write_text(s,encoding="utf-8")
patches.write_text(p,encoding="utf-8")

# Keep every runtime mirror byte-identical after the final callback repair.
for name in ["app.js","patches.js","persist.js","sw.js","index.html"]:
    candidates=[root/name,root/"WEB_VERSION"/name,root/"app/src/main/assets/www"/name]
    existing=[x for x in candidates if x.is_file()]
    if len(existing)!=3:
        raise SystemExit(f"Missing runtime mirror for {name}")
    if name=="patches.js":
        data=existing[0].read_bytes()
        for x in existing[1:]: x.write_bytes(data)
    hashes={hashlib.sha256(x.read_bytes()).hexdigest() for x in existing}
    if len(hashes)!=1:
        raise SystemExit(f"Runtime mirrors diverged for {name}")
print("FIX488 applied: A4 portrait PDF export and unified Android JPG-save completion callbacks.")
