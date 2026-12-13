from pathlib import Path
import base64
import gzip
import hashlib
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
APP = [ROOT/'app.js', ROOT/'app/app.js', ROOT/'WEB_VERSION/app.js', ROOT/'app/src/main/assets/www/app.js']
PATCHES = [ROOT/'patches.js', ROOT/'WEB_VERSION/patches.js', ROOT/'app/src/main/assets/www/patches.js']
PATCH_B64 = ROOT/'scripts/apply_personnel_refinements.patch.gz.b64'

def check_group(paths, label):
    missing=[str(p.relative_to(ROOT)) for p in paths if not p.is_file()]
    if missing: raise SystemExit(f'Missing {label} files: {missing}')
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    if len(hashes)!=1: raise SystemExit(f'{label} mirrors are not synchronized')

check_group(APP,'app.js')
check_group(PATCHES,'patches.js')
markers=(b'window.mineCanEditRecords=',b'function personnelReportHtml()',b'function printEngineerDocuments(i)')
if all(all(m in p.read_bytes() for m in markers) for p in APP) and all(b'const canDelete=()=>isAdmin()' in p.read_bytes() for p in PATCHES):
    print('Personnel refinements already present; no changes required.')
else:
    if not PATCH_B64.is_file(): raise SystemExit(f'Missing patch payload: {PATCH_B64}')
    raw=gzip.decompress(base64.b64decode(PATCH_B64.read_text(encoding='ascii')))
    import tempfile
    with tempfile.NamedTemporaryFile(prefix='personnel-',suffix='.patch',dir=ROOT,delete=False) as tmp:
        tmp.write(raw); patch_path=Path(tmp.name)
    try:
        result=subprocess.run(['patch','--batch','--forward','-p1','-i',str(patch_path)],cwd=ROOT,text=True,capture_output=True)
        print(result.stdout)
        if result.returncode:
            # FIX436 can alter the machinery form context before this patch is applied.
            # All other hunks are still applied by patch(1); repair the two known guard anchors directly.
            app_path=ROOT/'app.js'
            app_text=app_path.read_text(encoding='utf-8')
            app_text=app_text.replace("function machineryFormPage(name,fields,editIndex=-1){if(editIndex>=0&&role!=='مدیریت')", "function machineryFormPage(name,fields,editIndex=-1){if(editIndex>=0&&!window.mineCanEditRecords())")
            app_text=app_text.replace("function formPage(name,fields,editIndex=-1){if(editIndex>=0&&role!=='مدیریت')", "function formPage(name,fields,editIndex=-1){if(editIndex>=0&&!window.mineCanEditRecords())")
            app_text=app_text.replace('<button class="back" onclick="renderHome()">بازگشت</button><h2>${esc(name)}</h2><form id="recordForm">','<button class="back" onclick="${name===\'کارمندان\'?\'personnelMenu()\':\'renderHome()\'}">بازگشت</button><h2>${esc(name)}</h2><form id="recordForm">')
            app_text=app_text.replace("if(editing){let f=recordForm;for(const [key,val] of Object.entries(editing)){let el=f.elements.namedItem(key);if(el&&el.type!=='file')el.value=val??''}}setupSignatureCanvases();","if(editing){let f=recordForm;for(const [key,val] of Object.entries(editing)){let el=f.elements.namedItem(key);if(el&&el.type!=='file')el.value=val??''}let full=f.elements.namedItem('نام و نام خانوادگی');if(full&&!full.value)full.value=[editing['نام'],editing['نام خانوادگی']].filter(Boolean).join(' ')}setupSignatureCanvases();")
            app_text=app_text.replace("let r=normalizeMoneyFields(await fileInputsToData(e.target));if(editing){","let r=normalizeMoneyFields(await fileInputsToData(e.target));if(name==='کارمندان'){let full=String(r['نام و نام خانوادگی']||'').trim().replace(/\\s+/g,' '),parts=full.split(' ');r['نام']=parts.shift()||'';r['نام خانوادگی']=parts.join(' ')}if(editing){")
            if "function formPage(name,fields,editIndex=-1){if(editIndex>=0&&!window.mineCanEditRecords())" not in app_text or "name==='کارمندان'?'personnelMenu()':'renderHome()'" not in app_text:
                raise SystemExit('Could not repair the form edit/back route after FIX436')
            app_path.write_text(app_text,encoding='utf-8')
            reject=ROOT/'app.js.rej'
            if reject.exists(): reject.unlink()
    finally:
        patch_path.unlink(missing_ok=True)
    # FIX431 synchronizes the runtime; mirror the now-patched root files to every shipped entrypoint.
    for mirror in APP[1:]: mirror.write_bytes(APP[0].read_bytes())
    for mirror in PATCHES[1:]: mirror.write_bytes(PATCHES[0].read_bytes())
    check_group(APP,'app.js')
    check_group(PATCHES,'patches.js')

app=APP[0].read_text(encoding='utf-8')
patches=PATCHES[0].read_text(encoding='utf-8')
# Repair the management-issued permission fields if an earlier archive normalization dropped them.
if 'record.permissions={edit:' not in patches:
    anchor='record.access=Array.from(form.querySelectorAll("[name=access]:checked")).map(x=>x.value);'
    if patches.count(anchor)!=1:
        raise SystemExit('Cannot restore engineer permission persistence: save-handler anchor missing')
    patches=patches.replace(anchor,anchor+'record.permissions={edit:!!form.elements.namedItem("permissionEdit")?.checked,delete:!!form.elements.namedItem("permissionDelete")?.checked};',1)
if 'window.mineEngineerPermissions={edit:row.permissions?.edit===true,delete:row.permissions?.delete===true}' not in patches:
    anchor='allowedModules=row.access||modules.filter(x=>!["مدیران","تنظیمات","پشتیبان‌گیری"].includes(x));'
    if patches.count(anchor)!=1:
        raise SystemExit('Cannot restore engineer permission loading: login anchor missing')
    patches=patches.replace(anchor,anchor+'window.mineEngineerPermissions={edit:row.permissions?.edit===true,delete:row.permissions?.delete===true};',1)
for mirror in PATCHES:
    mirror.write_text(patches,encoding='utf-8')
check_group(PATCHES,'patches.js')
required_app=["'نام و نام خانوادگی'","'متن قرارداد'","'بارگذاری مدارک'","function printEngineerDocuments(i)","function previewPersonnelReport()","name==='کارمندان'?'personnelMenu()':'renderHome()'"]
for token in required_app:
    if token not in app: raise SystemExit(f'Personnel validation failed: {token}')
if 'personFinancePage()' in app[app.find('function personnelMenu()'):app.find('function personnelPage(')]:
    raise SystemExit('Personnel finance tile was not removed')
if 'record.permissions={edit:' not in patches:
    raise SystemExit('Engineer permissions are not persisted by the active form handler')
if 'window.mineEngineerPermissions={edit:row.permissions?.edit===true,delete:row.permissions?.delete===true}' not in patches:
    raise SystemExit('Engineer permissions are not loaded on login')
print('Personnel fields, report, return routing and permission checks validated.')
