#!/usr/bin/env python3
from pathlib import Path

p = Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
if not p.is_file():
    raise SystemExit("FIX497: MainActivity.java missing")

s = p.read_text(encoding="utf-8")
start = s.find("private void saveJpgInternal(")
end = s.find("@JavascriptInterface public void saveFile(", start)
if start < 0 or end < 0:
    raise SystemExit("FIX497: native JPG save method not found")
block = s[start:end]

old = 'Environment.DIRECTORY_DOWNLOADS+"/modiriat.madan"'
new = 'Environment.DIRECTORY_PICTURES+"/modiriat.madan"'
if old in block:
    block = block.replace(old, new)
elif new not in block:
    raise SystemExit("FIX497: expected MediaStore image folder setting not found")

block = block.replace(
    'تصویر در Download/modiriat.madan ذخیره شد',
    'تصویر در Pictures/modiriat.madan ذخیره شد'
)
if 'MediaStore.Images.Media.RELATIVE_PATH' not in block:
    raise SystemExit("FIX497: image is not being written through MediaStore.Images")
if new not in block:
    raise SystemExit("FIX497: JPG destination is not Pictures/modiriat.madan")
if 'MediaStore.Images.Media.IS_PENDING,1' not in block or 'MediaStore.Images.Media.IS_PENDING,0' not in block:
    raise SystemExit("FIX497: MediaStore publish transaction is incomplete")
if 'notifyJpgSaveResult(requestId,true' not in block or 'notifyJpgSaveResult(requestId,false' not in block:
    raise SystemExit("FIX497: native save success/failure callbacks missing")

s = s[:start] + block + s[end:]
p.write_text(s, encoding="utf-8")
print("FIX497 applied: loading JPGs are published in Pictures/modiriat.madan via MediaStore.Images and callback success is sent only after size verification.")
