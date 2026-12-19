#!/usr/bin/env python3
from pathlib import Path

p = Path("app/src/main/assets/www/patches.js")
if not p.is_file():
    raise SystemExit("FIX499: active loading report patches.js not found")
s = p.read_text(encoding="utf-8")
old = "${items.map(x=>card(x.r,x.i)).join('')}</details>"
new = "${items.map(x=>card(x.r,x.i)+((role==='مدیریت'||(window.mineCanDeleteRecords&&window.mineCanDeleteRecords()))?\x60<button type=\"button\" class=\"f348-delete-loading danger\" data-delete-record=\"1\" onclick=\"window.deleteLoading315(${Number(x.r.__loadingIndex)})\">حذف این بارگیری</button>\x60:'' )).join('')}</details>"
if old in s:
    s=s.replace(old,new,1)
elif new not in s:
    raise SystemExit("FIX499: active report driver/destination folder template not found")
if 'class="f348-delete-loading danger" data-delete-record="1"' not in s:
    raise SystemExit("FIX499: delete control was not inserted")
if "window.deleteLoading315(${Number(x.r.__loadingIndex)})" not in s:
    raise SystemExit("FIX499: delete action does not use original record index")
p.write_text(s,encoding="utf-8")
print("FIX499: delete button added to every loading card inside report driver/destination folders; uses original saved-record index and existing permission/confirmation safeguards.")
