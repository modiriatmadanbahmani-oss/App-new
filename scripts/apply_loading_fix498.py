#!/usr/bin/env python3
from pathlib import Path
import hashlib

paths = [
    Path("app.js"),
    Path("WEB_VERSION/app.js"),
    Path("app/src/main/assets/www/app.js"),
]
old = "${role==='مدیریت'?\x60<button type=\"button\" onclick=\"editLoading(${i})\">ویرایش</button> <button type=\"button\" onclick=\"deleteLoading315(${i})\">حذف</button>\x60:''}"
new = "${(window.mineCanEditRecords&&window.mineCanEditRecords())?\x60<button type=\"button\" onclick=\"editLoading(${i})\">ویرایش</button>\x60:''} ${(window.mineCanDeleteRecords&&window.mineCanDeleteRecords())?\x60<button type=\"button\" class=\"danger\" onclick=\"deleteLoading315(${i})\">حذف بارگیری</button>\x60:''}"

for p in paths:
    if not p.is_file():
        raise SystemExit(f"FIX498: runtime mirror missing: {p}")
    s = p.read_text(encoding="utf-8")
    if old in s:
        s = s.replace(old, new, 1)
        p.write_text(s, encoding="utf-8")
    elif new not in s:
        raise SystemExit(f"FIX498: expected driver-file action block not found in {p}")
    if "mineCanDeleteRecords&&window.mineCanDeleteRecords()" not in s:
        raise SystemExit(f"FIX498: delete permission gate missing in {p}")
    if 'onclick="deleteLoading315(${i})">حذف بارگیری' not in s:
        raise SystemExit(f"FIX498: delete button missing in {p}")

hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
if len(set(hashes)) != 1:
    raise SystemExit("FIX498: runtime app.js mirrors are not synchronized")
print("FIX498 applied to all three synchronized runtime mirrors: per-loading delete button is available inside driver folders, guarded by delete permission.")
