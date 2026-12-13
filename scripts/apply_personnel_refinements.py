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
        if result.returncode:
            sys.stderr.write(result.stdout+result.stderr)
            raise SystemExit('Could not apply personnel refinements patch cleanly')
        print(result.stdout)
    finally:
        patch_path.unlink(missing_ok=True)
    check_group(APP,'app.js')
    check_group(PATCHES,'patches.js')

app=APP[0].read_text(encoding='utf-8')
patches=PATCHES[0].read_text(encoding='utf-8')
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
