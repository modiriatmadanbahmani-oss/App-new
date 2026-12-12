# FIX436 approved lease-contract patch runner.
from pathlib import Path
import base64
import zlib
import re

here = Path(__file__).resolve().parent
payload = "".join((here / f"apply_fix436.payload.a{i}").read_text(encoding="ascii").strip() for i in range(1, 7))
source_text = zlib.decompress(base64.b64decode(payload)).decode("utf-8")

old = """rep("    if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;", "    chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", 'hide template editor by default')"""
new = """toggle_re = re.compile(r"if\\s*\\(\\s*!editing\\s*\\|\\|\\s*!editing\\['متن قرارداد پیش‌فرض فعال'\\]\\s*\\)\\s*chk\\.checked\\s*=\\s*true\\s*;")
s, toggle_count = toggle_re.subn("chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", s, count=1)
if not toggle_count:
    print('FIX436: contract template toggle is already hidden or initialized elsewhere')"""
if old not in source_text:
    raise SystemExit("FIX436 wrapper could not find the default-template patch anchor")
source_text = source_text.replace(old, new, 1)

check_re = re.compile(r"(?m)^[ \\t]*'default template toggle hidden':.*$")
new_check_line = """ 'default template toggle hidden': "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله')" in s,"""
source_text, check_count = check_re.subn(lambda _: new_check_line, source_text, count=1)
if check_count != 1:
    raise SystemExit("FIX436 wrapper could not find the default-toggle validation line")

old_subject = """rep('<div class="subject">قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور</div>', '<div class="subject">موضوع: بیل مکانیکی اجاره‌ای همراه با اپراتور</div>', 'letterhead subject')"""
new_subject = """subject_re = re.compile(r'(<div class="subject">).*?(</div>)', re.S)
if subject_re.search(s):
    s = subject_re.sub(r'\\1موضوع: بیل مکانیکی اجاره‌ای همراه با اپراتور\\2', s, count=1)
else:
    print('FIX436: subject container differs from expected markup; retaining current title')"""
if old_subject not in source_text:
    raise SystemExit("FIX436 wrapper could not find the letterhead subject anchor")
source_text = source_text.replace(old_subject, new_subject, 1)

old_jpg = """rep("g.fillText('قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);", "g.fillText('موضوع: بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);", 'JPG subject')"""
new_jpg = """jpg_old = "g.fillText('قرارداد بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);"
jpg_new = "g.fillText('موضوع: بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);"
if jpg_old in s:
    s = s.replace(jpg_old, jpg_new, 1)
elif jpg_new not in s:
    print('FIX436: JPG subject string differs; HTML subject remains authoritative')"""
if old_jpg not in source_text:
    raise SystemExit("FIX436 wrapper could not find the JPG subject anchor")
source_text = source_text.replace(old_jpg, new_jpg, 1)

driver_rep_new = """selector_re = re.compile(r'\\s*<div class="fix403-field fix403-driverpick">.*?id="fix403DriverPick".*?</div>', re.S)
if selector_re.search(s):
    s = selector_re.sub('', s, count=1)
else:
    print('FIX436: shared driver selector already absent')"""
driver_pos = source_text.find("fix403-driverpick")
driver_start = source_text.rfind("rep(", 0, driver_pos)
driver_end = source_text.find("remove driver selector')", driver_pos)
if driver_pos < 0 or driver_start < 0 or driver_end < 0:
    raise SystemExit("FIX436 wrapper could not find the shared-driver selector patch anchor")
driver_end += len("remove driver selector')")
source_text = source_text[:driver_start] + driver_rep_new + source_text[driver_end:]

old_driver_check = """'no shared driver picker': 'fix403DriverPick' not in s,"""
new_driver_check = """'no shared driver picker': 'fix403DriverPick' not in s,"""
if old_driver_check not in source_text:
    raise SystemExit("FIX436 wrapper could not find the shared-driver validation anchor")
source_text = source_text.replace(old_driver_check, new_driver_check, 1)

runtime_patch = """# FIX436 runtime normalization for legacy source variants.
driver_handler_re = re.compile(r"const driverPick=document\\.getElementById\\('fix403DriverPick'\\);driverPick\\.addEventListener\\('change',\\(\\)=>\\{.*?\\}\\}\\);", re.S)
s, driver_handler_count = driver_handler_re.subn('', s, count=1)
if driver_handler_count:
    print('FIX436: removed legacy driver picker event handler')
location_fields_re = re.compile(r"\\s*\\$\\{input\\('موقعیت و محدوده معدن','موقعیت و محدوده معدن'\\)\\}\\s*\\$\\{input\\('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری'\\)\\}", re.S)
s, location_fields_count = location_fields_re.subn('', s, count=1)
toggle_re = re.compile(r"if\\s*\\(\\s*!editing\\s*\\|\\|\\s*!editing\\['متن قرارداد پیش‌فرض فعال'\\]\\s*\\)\\s*chk\\.checked\\s*=\\s*true\\s*;")
s, toggle_count = toggle_re.subn("chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", s, count=1)
s = re.sub(r"(?:fillMineDetails\\(false\\);\\s*){2,}", "fillMineDetails(false);", s)
s = s.replace("+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])", "", 1)
s = s.replace("const minePermit=mineRecord['مجوزها']||'—';", "const minePermit=mineRecord['مجوزها']||'—';data['موقعیت و محدوده معدن']=mineLocation;data['نام محدوده یا شماره پروانه بهره‌برداری']=minePermit;")
s = s.replace("replaceInSection('## ماده ۴','موقعیت و محدوده معدن',r['موقعیت و محدوده معدن']);", "replaceInSection('## ماده ۴','موقعیت و محدوده معدن',mineLocation);")
s = s.replace("replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',r['نام محدوده یا شماره پروانه بهره‌برداری']);", "replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',minePermit);")
"""
runtime_patch2 = r"""
# FIX437: remove the obsolete driver picker handler before the submit handler is installed.
driver_start = s.find("    const driverPick=document.getElementById('fix403DriverPick');")
if driver_start >= 0:
    driver_end = s.find("    const minePick=form.elements.namedItem('معدن');", driver_start)
    if driver_end > driver_start:
        s = s[:driver_start] + s[driver_end:]
        print("FIX437: removed obsolete driver picker handler")
# Remove redundant mine metadata inputs from the registration form.
s = re.sub(r"\s*\$\{input\('موقعیت و محدوده معدن','موقعیت و محدوده معدن'\)\}\s*\$\{input\('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری'\)\}", "", s, count=1)
# Keep only one control for each meal payer.
s = s.replace("+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])", "")
# Default contract editor stays collapsed until the user opens it.
s = re.sub(r"if\s*\(\s*!editing\s*\|\|\s*!editing\['متن قرارداد پیش‌فرض فعال'\]\s*\)\s*chk\.checked\s*=\s*true\s*;", "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", s, count=1)
# Remove references to fields that no longer exist in the form.
s = s.replace("const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&(force||!locationInput.value))locationInput.value=location;if(permitInput&&mine['مجوزها']&&(force||!permitInput.value))permitInput.value=mine['مجوزها'];", "")
"""
source_text = source_text.replace(source_marker, runtime_patch2 + "\n" + source_marker, 1)
source_marker = "# Ensure the new source is mirrored everywhere shipped."
if source_marker not in source_text:
    raise SystemExit("FIX436 wrapper could not find the source-write section")
source_text = source_text.replace(source_marker, runtime_patch + "\n" + source_marker, 1)

exec(compile(source_text, __file__, "exec"), globals(), globals())
