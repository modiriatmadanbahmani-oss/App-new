#!/usr/bin/env python3
from pathlib import Path

p = Path("app/src/main/assets/www/app.js")
if not p.is_file():
    raise SystemExit("FIX498: loading reports app.js missing")

s = p.read_text(encoding="utf-8")
old = "${role==='مدیریت'?\x60<button type=\"button\" onclick=\"editLoading(${i})\">ویرایش</button> <button type=\"button\" onclick=\"deleteLoading315(${i})\">حذف</button>\x60:''}"
new = "${(window.mineCanEditRecords&&window.mineCanEditRecords())?\x60<button type=\"button\" onclick=\"editLoading(${i})\">ویرایش</button>\x60:''} ${(window.mineCanDeleteRecords&&window.mineCanDeleteRecords())?\x60<button type=\"button\" class=\"danger\" onclick=\"deleteLoading315(${i})\">حذف بارگیری</button>\x60:''}"
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("FIX498: expected driver-file record action block not found")

if "mineCanDeleteRecords&&window.mineCanDeleteRecords()" not in s:
    raise SystemExit("FIX498: delete permission gate missing")
if 'onclick="deleteLoading315(${i})">حذف بارگیری' not in s:
    raise SystemExit("FIX498: per-record delete button missing")

p.write_text(s, encoding="utf-8")
print("FIX498 applied: each loading record inside the driver folders now shows a delete button to users with delete permission; existing confirmation and safe delete handler are preserved.")
