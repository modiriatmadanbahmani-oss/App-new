#!/usr/bin/env python3
from pathlib import Path
import shutil

# FIX501: correct WebView CSS-pixel to native-pixel conversion.
java = Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
j = java.read_text(encoding="utf-8")
old_scale = "float scale=activity.getResources().getDisplayMetrics().density*target.getScale();"
new_scale = "float scale=target.getScale(); // WebView.getScale already converts CSS pixels to native view pixels; do not multiply density twice."
if old_scale in j:
    j = j.replace(old_scale, new_scale, 1)
elif new_scale not in j:
    raise SystemExit("FIX501: expected WebView capture scale expression not found")
if "float scale=target.getScale();" not in j:
    raise SystemExit("FIX501: native preview capture scale fix missing")
java.write_text(j, encoding="utf-8")

# Move delete action from below each report card into the same top action row as edit.
p = Path("app/src/main/assets/www/patches.js")
s = p.read_text(encoding="utf-8")
old_folder = "items.map(x=>card(x.r,x.i)+((role==='مدیریت'||(window.mineCanDeleteRecords&&window.mineCanDeleteRecords()))?\x60<button type=\"button\" class=\"f348-delete-loading danger\" data-delete-record=\"1\" onclick=\"window.deleteLoading315(${Number(x.r.__loadingIndex)})\">حذف این بارگیری</button>\x60:'' )).join('')"
new_folder = "items.map(x=>card(x.r,x.i)).join('')"
if old_folder in s:
    s = s.replace(old_folder, new_folder, 1)
elif new_folder not in s:
    raise SystemExit("FIX501: report folder card template not found")

old_actions = """    if(role==='مدیریت'||(window.mineCanEditRecords&&window.mineCanEditRecords())){view.querySelectorAll('.f348-sheet').forEach(sheet=>{const idx=Number(sheet.dataset.recordIndex),row=rows.find(r=>r.__loadingIndex===idx);if(!row)return;const b=document.createElement('button');b.type='button';b.className='f348-edit-loading';b.textContent='ویرایش بارگیری';b.addEventListener('click',()=>window.loadingPage(idx));sheet.insertBefore(b,sheet.firstChild);});}"""
new_actions = """    view.querySelectorAll('.f348-sheet').forEach(sheet=>{
      const idx=Number(sheet.dataset.recordIndex);
      if(!Number.isFinite(idx)||idx<0)return;
      const actions=document.createElement('div');
      actions.className='f348-record-actions';
      actions.style.cssText='display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 8px;justify-content:flex-start';
      if(role==='مدیریت'||(window.mineCanEditRecords&&window.mineCanEditRecords())){
        const edit=document.createElement('button');edit.type='button';edit.className='f348-edit-loading';edit.textContent='ویرایش بارگیری';
        edit.style.margin='0';edit.addEventListener('click',()=>window.loadingPage(idx));actions.appendChild(edit);
      }
      if(role==='مدیریت'||(window.mineCanDeleteRecords&&window.mineCanDeleteRecords())){
        const del=document.createElement('button');del.type='button';del.className='f348-delete-loading danger';del.dataset.deleteRecord='1';del.textContent='حذف بارگیری';
        del.style.cssText='display:block;margin:0;padding:9px 16px;border:0;border-radius:7px;background:#a83232;color:#fff;font:bold 10pt Tahoma';
        del.addEventListener('click',()=>window.deleteLoading315(idx));actions.appendChild(del);
      }
      if(actions.childElementCount)sheet.insertBefore(actions,sheet.firstChild);
    });"""
if old_actions in s:
    s = s.replace(old_actions, new_actions, 1)
elif new_actions not in s:
    raise SystemExit("FIX501: report action toolbar insertion point not found")
if "float scale=target.getScale();" not in j or "f348-record-actions" not in s or "items.map(x=>card(x.r,x.i)).join('')" not in s:
    raise SystemExit("FIX501: final validation failed")
p.write_text(s, encoding="utf-8")

# Synchronize all active runtime copies after applying the two targeted changes.
for name in ("app.js", "patches.js"):
    src = Path("app/src/main/assets/www") / name
    for dst in (Path(name), Path("WEB_VERSION") / name):
        if dst.exists():
            shutil.copyfile(src, dst)

print("FIX501: corrected WebView capture scale without double density multiplication; moved each report delete button into the top action row beside Edit; synchronized runtime mirrors.")
