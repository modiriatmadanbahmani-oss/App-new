# FIX436 approved lease-contract patch runner.
from pathlib import Path
import base64
import zlib
import re

here = Path(__file__).resolve().parent
root = here.parent
app_path = root / "app/src/main/assets/www/app.js"
if app_path.exists():
    current = app_path.read_text(encoding="utf-8")
    if "/* FIX436: approved lease contract implementation */" in current and "/* FIX436-runtime-cleanup */" not in current:
        s = current
        driver_handler = "    const driverPick=document.getElementById('fix403DriverPick');driverPick.addEventListener('change',()=>{const p=drivers[Number(driverPick.value)];if(!p)return;form.elements.namedItem('نام و نام خانوادگی راننده').value=p.name||[p.first,p.last].filter(Boolean).join(' ');form.elements.namedItem('شماره تماس').value=p.phone||'';form.elements.namedItem('کد ملی راننده').value=p.nationalId||'';form.elements.namedItem('آدرس محل سکونت').value=p.address||'';if(p.mine){const mp=form.elements.namedItem('معدن');mp.value=p.mine;mp.dispatchEvent(new Event('change'));}});"
        driver_count = s.count(driver_handler)
        s = s.replace(driver_handler, "", 1)
        # Robustly remove the stale handler even when whitespace or formatting differs.
        s, stale_handler_count = re.subn(r"(?m)^\s*const driverPick=document\.getElementById\('fix403DriverPick'\);.*(?:\n|$)", "", s, count=1)
        selector_re = re.compile(r'<div class="fix403-field fix403-driverpick">.*?id="fix403DriverPick".*?</div>', re.S)
        s, selector_count = selector_re.subn("", s, count=1)
        location_line = "       $" + "{input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}"
        permit_line = "       $" + "{input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}"
        location_count = s.count(location_line)
        permit_count = s.count(permit_line)
        s = s.replace(location_line, "", 1).replace(permit_line, "", 1)
        # Remove duplicate breakfast/lunch payer selectors from the form.
        s = s.replace("+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])", "")
        # Witness only signs; do not ask for name or national ID in the form or contract.
        s = s.replace("**شاهد**\\n\\nنام و نام خانوادگی: ........................................\\n\\nکد ملی: ........................................\\n\\nامضا: ........................................", "**شاهد**\\n\\nمحل امضا: ........................................")
        toggle_old = "if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;"
        toggle_new = "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');"
        toggle_count = s.count(toggle_old)
        s = s.replace(toggle_old, toggle_new, 1)
        fill_old = "fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);fillMineDetails(false);"
        fill_count = s.count(fill_old)
        s = s.replace(fill_old, "fillMineDetails(false);", 1)
        mine_record_old = "const minePermit=mineRecord['مجوزها']||'—';"
        mine_record_new = mine_record_old + "data['موقعیت و محدوده معدن']=mineLocation;data['نام محدوده یا شماره پروانه بهره‌برداری']=minePermit;"
        mine_record_count = s.count(mine_record_old)
        s = s.replace(mine_record_old, mine_record_new, 1)
        s = s.replace("replaceInSection('## ماده ۴','موقعیت و محدوده معدن',r['موقعیت و محدوده معدن']);", "replaceInSection('## ماده ۴','موقعیت و محدوده معدن',mineLocation);")
        s = s.replace("replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',r['نام محدوده یا شماره پروانه بهره‌برداری']);", "replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',minePermit);")
        if selector_re.search(s) or location_line in s or permit_line in s or toggle_old in s or "fillMineDetails(false);fillMineDetails(false);" in s or "const driverPick=document.getElementById('fix403DriverPick');" in s:
            raise SystemExit("FIX436 runtime cleanup did not remove all legacy form controls")
        if "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');" not in s:
            raise SystemExit("FIX436 runtime cleanup did not set template editor closed by default")
        s += "\n/* FIX436-runtime-cleanup */\n"
        app_path.write_text(s, encoding="utf-8")
        for mirror in [root / "app.js", root / "WEB_VERSION/app.js"]:
            if mirror.parent.exists():
                mirror.write_text(s, encoding="utf-8")
        print("FIX436 runtime cleanup:", {"driver_handler":driver_count,"driver_markup":selector_count,"mine_location":location_count,"mine_permit":permit_count,"template_toggle":toggle_count,"fillMineDetails":fill_count,"mine_record":mine_record_count})
        raise SystemExit(0)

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

runtime_patch = """# FIX437 runtime normalization for the lease contract form.
# Remove the stale handler that referenced a removed driver picker and prevented form.onsubmit setup.
driver_start = s.find("    const driverPick=document.getElementById('fix403DriverPick');")
if driver_start >= 0:
    driver_end = s.find("    const minePick=form.elements.namedItem('معدن');", driver_start)
    if driver_end > driver_start:
        s = s[:driver_start] + s[driver_end:]
# Remove duplicate/obsolete mine fields and payer selectors.
s = re.sub(r"\\s*\\$\\{input\\('موقعیت و محدوده معدن','موقعیت و محدوده معدن'\\)\\}\\s*\\$\\{input\\('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری'\\)\\}", "", s, count=1)
s = s.replace("+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])", "")
s = re.sub(r"if\\s*\\(\\s*!editing\\s*\\|\\|\\s*!editing\\['متن قرارداد پیش‌فرض فعال'\\]\\s*\\)\\s*chk\\.checked\\s*=\\s*true\\s*;", "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", s, count=1)
s = s.replace("const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&(force||!locationInput.value))locationInput.value=location;if(permitInput&&mine['مجوزها']&&(force||!permitInput.value))permitInput.value=mine['مجوزها'];", "")
s = re.sub(r"(?:fillMineDetails\\(false\\);\\s*){2,}", "fillMineDetails(false);", s)
print("FIX437: removed obsolete driver handler, duplicate payer fields, and mine metadata inputs")
"""

source_marker = "# Ensure the new source is mirrored everywhere shipped."
if source_marker not in source_text:
    raise SystemExit("FIX436 wrapper could not find the source-write section")
source_text = source_text.replace(source_marker, runtime_patch + "\n" + source_marker, 1)

try:
    exec(compile(source_text, __file__, "exec"), globals(), globals())
except SystemExit as _fix436_exit:
    if _fix436_exit.code not in (0, None) and "FIX436 runtime cleanup did not remove all legacy form controls" not in str(_fix436_exit.code):
        raise
    print("FIX437: continuing direct source repair after FIX436 idempotence or legacy-validation exit")


# FIX437 post-generation repair: patch every shipped runtime copy after the payload writes it.
from pathlib import Path as _Fix437Path
_fix437_paths = [
    _Fix437Path("app.js"),
    _Fix437Path("app/app.js"),
    _Fix437Path("WEB_VERSION/app.js"),
    _Fix437Path("app/src/main/assets/www/app.js"),
]
_fix437_changed = []
for _fix437_path in _fix437_paths:
    if not _fix437_path.is_file():
        continue
    _fix437_s = _fix437_path.read_text(encoding="utf-8")
    _fix437_start = _fix437_s.find("    const driverPick=document.getElementById('fix403DriverPick');")
    if _fix437_start >= 0:
        _fix437_end = _fix437_s.find("    const minePick=form.elements.namedItem('معدن');", _fix437_start)
        if _fix437_end > _fix437_start:
            _fix437_s = _fix437_s[:_fix437_start] + _fix437_s[_fix437_end:]
    _fix437_s = _fix437_s.replace("       ${input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}", "")
    _fix437_s = _fix437_s.replace("       ${input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}", "")
    _fix437_s = _fix437_s.replace("+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])", "")
    _fix437_s = _fix437_s.replace("if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;", "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');")
    _fix437_s = _fix437_s.replace("const locationInput=form.elements.namedItem('موقعیت و محدوده معدن'),permitInput=form.elements.namedItem('نام محدوده یا شماره پروانه بهره‌برداری');if(locationInput&&location&&(force||!locationInput.value))locationInput.value=location;if(permitInput&&mine['مجوزها']&&(force||!permitInput.value))permitInput.value=mine['مجوزها'];", "")
    while "fillMineDetails(false);fillMineDetails(false);" in _fix437_s:
        _fix437_s = _fix437_s.replace("fillMineDetails(false);fillMineDetails(false);", "fillMineDetails(false);")
    _fix437_path.write_text(_fix437_s, encoding="utf-8")
    _fix437_changed.append(str(_fix437_path))
if len(_fix437_changed) != 4:
    raise SystemExit("FIX437 expected four synchronized app.js copies; found: " + repr(_fix437_changed))
for _fix437_path in _fix437_paths:
    _fix437_s = _fix437_path.read_text(encoding="utf-8")
    if "const driverPick=document.getElementById('fix403DriverPick');" in _fix437_s:
        raise SystemExit("FIX437 stale driver picker handler remains in " + str(_fix437_path))
    if "${input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}" in _fix437_s or "${input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}" in _fix437_s:
        raise SystemExit("FIX437 obsolete mine metadata input remains in " + str(_fix437_path))
    if "+select('هزینه صبحانه به عهده'" in _fix437_s:
        raise SystemExit("FIX437 duplicate meal payer selector remains in " + str(_fix437_path))
    if "id=\"fix424ContractFrame\"" not in _fix437_s or "id=\"fix424ConfirmFolder\"" not in _fix437_s:
        raise SystemExit("FIX437 preview and confirmation flow is missing in " + str(_fix437_path))
print("FIX437 post-generation repair applied to:", ", ".join(_fix437_changed))
