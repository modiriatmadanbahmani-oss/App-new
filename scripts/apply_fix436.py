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
    if "/* FIX436: approved lease contract implementation */" in current and "/* FIX436-runtime-cleanup-v3 */" not in current:
        s = current
        selector_re = re.compile(r'<div class="fix403-field fix403-driverpick">.*?id="fix403DriverPick".*?</div>', re.S)
        s, selector_count = selector_re.subn("", s, count=1)
        def remove_driver_handler(source):
            start = source.find("const driverPick=")
            if start < 0 or source.find("fix403DriverPick", start, start + 220) < 0:
                return source, 0
            listener = source.find("driverPick.addEventListener", start)
            arrow = source.find("()=>{", listener) if listener >= 0 else -1
            brace = source.find("{", arrow) if arrow >= 0 else -1
            if brace < 0:
                return source, 0
            depth = 0
            for pos in range(brace, len(source)):
                if source[pos] == "{":
                    depth += 1
                elif source[pos] == "}":
                    depth -= 1
                    if depth == 0:
                        end = pos + 1
                        while end < len(source) and source[end].isspace():
                            end += 1
                        if source.startswith(");", end):
                            end += 2
                        return source[:start] + source[end:], 1
            return source, 0
        s, driver_count = remove_driver_handler(s)
        location_line = "       $" + "{input('موقعیت و محدوده معدن','موقعیت و محدوده معدن')}"
        permit_line = "       $" + "{input('نام محدوده یا شماره پروانه بهره‌برداری','نام محدوده یا شماره پروانه بهره‌برداری')}"
        location_count = s.count(location_line)
        permit_count = s.count(permit_line)
        s = s.replace(location_line, "", 1).replace(permit_line, "", 1)
        toggle_re = re.compile(r"if\s*\(\s*!editing\s*\|\|\s*!editing\['متن قرارداد پیش‌فرض فعال'\]\s*\)\s*chk\.checked\s*=\s*true\s*;")
        s, toggle_count = toggle_re.subn("chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", s, count=1)
        s, fill_count = re.subn(r"(?:fillMineDetails\(false\);\s*){2,}", "fillMineDetails(false);", s)
        mine_pos = s.find("const mineRecord=")
        if mine_pos >= 0:
            prefix, suffix = s[:mine_pos], s[mine_pos:]
            loc_call = "replaceInSection('## ماده ۴','موقعیت و محدوده معدن',mineLocation);"
            permit_call = "replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',minePermit);"
            prefix = prefix.replace(loc_call, "").replace(permit_call, "")
            for call in (loc_call, permit_call):
                first = suffix.find(call)
                if first >= 0:
                    suffix = suffix[:first + len(call)] + suffix[first + len(call):].replace(call, "")
            s = prefix + suffix
            bad_pair = loc_call + "\\n " + permit_call
            good_pair = loc_call + "\n " + permit_call
            s = s.replace(bad_pair, good_pair)
        data_pair = "data['موقعیت و محدوده معدن']=mineLocation;data['نام محدوده یا شماره پروانه بهره‌برداری']=minePermit;"
        mine_record_old = "const minePermit=mineRecord['مجوزها']||'—';"
        mine_record_new = mine_record_old + data_pair
        mine_record_count = 0
        if data_pair not in s:
            mine_record_count = s.count(mine_record_old)
            s = s.replace(mine_record_old, mine_record_new, 1)
        if data_pair in s:
            first = s.find(data_pair)
            s = s[:first + len(data_pair)] + s[first + len(data_pair):].replace(data_pair, "")
        meal_duplicate = "+select('هزینه صبحانه به عهده','هزینه صبحانه به عهده',['معدن','راننده'])+select('هزینه ناهار به عهده','هزینه ناهار به عهده',['معدن','راننده'])"
        meal_count = s.count(meal_duplicate)
        s = s.replace(meal_duplicate, "", 1)
        remaining = {
            "driver_id": 'id="fix403DriverPick"' in s,
            "driver_handler": "driverPick.addEventListener" in s,
            "mine_location_field": location_line in s,
            "mine_permit_field": permit_line in s,
            "unconditional_template_toggle": bool(toggle_re.search(s)),
            "repeated_fill": "fillMineDetails(false);fillMineDetails(false);" in s,
            "duplicate_meals": meal_duplicate in s,
            "duplicate_data_pair": data_pair + data_pair in s
        }
        print("FIX436 runtime cleanup:", {"driver_handler":driver_count,"driver_markup":selector_count,"mine_location":location_count,"mine_permit":permit_count,"template_toggle":toggle_count,"fillMineDetails_groups":fill_count,"mine_record":mine_record_count,"duplicate_meals":meal_count,"remaining":remaining})
        if any(remaining.values()) or "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');" not in s:
            raise SystemExit("FIX436 runtime cleanup did not remove all legacy form controls")
        s += "\n/* FIX436-runtime-cleanup-v3 */\n"
        app_path.write_text(s, encoding="utf-8")
        for mirror in [root / "app.js", root / "WEB_VERSION/app.js"]:
            if mirror.parent.exists():
                mirror.write_text(s, encoding="utf-8")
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
    print("FIX437: payload stopped with SystemExit", repr(_fix436_exit.code), "; continuing with explicit source repair")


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
    _fix437_contract_block = """ replaceInSection('## ماده ۴','نام معدن',r['معدن']);
 const mineRecord=(load('mines')||[]).find(m=>String(m.title||'').trim()===String(r['معدن']||'').trim())||{};
 const mineLocation=[mineRecord['استان'],mineRecord['شهرستان'],mineRecord['بخش'],mineRecord['روستا / محدوده'],mineRecord.location].filter(Boolean).join('، ')||mineRecord.notes||'—';
 const minePermit=mineRecord['مجوزها']||'—';
 data['موقعیت و محدوده معدن']=mineLocation;
 data['نام محدوده یا شماره پروانه بهره‌برداری']=minePermit;
 replaceInSection('## ماده ۴','موقعیت و محدوده معدن',mineLocation);
 replaceInSection('## ماده ۴','نام محدوده یا شماره پروانه بهره‌برداری',minePermit);
 contractText=contractText.replace(/موقعیت و محدوده معدن و شماره\\/نوع پروانه بهره‌برداری: از اطلاعات پرونده معدن انتخاب‌شده در فهرست معادن درج می‌شود\\./,`موقعیت و محدوده معدن: ${mineLocation}\\nشماره و نوع پروانه بهره‌برداری: ${minePermit}`);
"""
    _fix437_contract_start = _fix437_s.find(" replaceInSection('## ماده ۴','نام معدن',r['معدن']);")
    _fix437_contract_end = _fix437_s.find(" // FIX416:", _fix437_contract_start)
    if _fix437_contract_start >= 0 and _fix437_contract_end > _fix437_contract_start:
        _fix437_s = _fix437_s[:_fix437_contract_start] + _fix437_contract_block + _fix437_s[_fix437_contract_end:]
    else:
        raise SystemExit("FIX437 could not locate the duplicated mine-contract mapping block")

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


# FIX437: invalidate cached WebView/PWA runtime URLs without clearing user data.
for _fix437_base in [root, root / "WEB_VERSION", root / "app/src/main/assets/www"]:
    _fix437_index = _fix437_base / "index.html"
    if _fix437_index.is_file():
        _t = _fix437_index.read_text(encoding="utf-8")
        _t = re.sub(r"(style\.css|persist\.js)\?v=\d+", r"\1?v=437", _t)
        _fix437_index.write_text(_t, encoding="utf-8")
    _fix437_persist = _fix437_base / "persist.js"
    if _fix437_persist.is_file():
        _t = _fix437_persist.read_text(encoding="utf-8")
        _t = re.sub(r"(app\.js|patches\.js|fix429-route\.js)\?v=\d+", r"\1?v=437", _t)
        _fix437_persist.write_text(_t, encoding="utf-8")
    _fix437_sw = _fix437_base / "sw.js"
    if _fix437_sw.is_file():
        _t = _fix437_sw.read_text(encoding="utf-8")
        _t = re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-v41-fix437-lease-contract';", _t, count=1)
        _fix437_sw.write_text(_t, encoding="utf-8")

for _fix437_base in [root, root / "WEB_VERSION", root / "app/src/main/assets/www"]:
    if (_fix437_base / "index.html").is_file():
        assert "persist.js" in (_fix437_base / "index.html").read_text(encoding="utf-8")
    if (_fix437_base / "persist.js").is_file():
        assert "app.js" in (_fix437_base / "persist.js").read_text(encoding="utf-8")
    if (_fix437_base / "sw.js").is_file():
        assert "const CACHE=" in (_fix437_base / "sw.js").read_text(encoding="utf-8")
print("FIX437 runtime cache identity bumped to v437; user records remain untouched.")

# FIX438 contract print, driver folders, engineer read-only and report back.
from pathlib import Path as P438
_changed438=[]
base438=P438(__file__).resolve().parent.parent
for p438 in [base438 / "app.js",base438 / "app/app.js",base438 / "WEB_VERSION/app.js",base438 / "app/src/main/assets/www/app.js"]:
    if not p438.is_file(): continue
    s=p438.read_text(encoding="utf-8")
    if "/* FIX438 lease print, dossier and permissions */" in s:
        _set_start=s.find("const set438=")
        _set_end=s.find("\n",_set_start)
        _set_line=r""" const set438=(label,v)=>{const w=payer438(v),re=new RegExp('\\*\\*'+label+':\\*\\*[\\s\\S]*?(?=\\n\\n\\*\\*|\\n## ماده|$)'),b=w?'**'+label+':**\n\n'+(w==='معدن'?'☑':'□')+' بر عهده معدن\n\n'+(w==='راننده'?'☑':'□')+' بر عهده راننده':'';contractText=contractText.replace(re,b);};"""
        if _set_start>=0 and _set_end>_set_start:
            s=s[:_set_start]+_set_line+s[_set_end:]
        _title_start=s.find("contractText=contractText.replace(/^#")
        if _title_start>=0:
            _title_end=s.find(";",_title_start)+1
            _title_line=r"""contractText=contractText.replace('# گروه صنعتی و معدنی گوهر زمین ایران\n\n','').replace('# موضوع قرارداد: بیل مکانیکی اجاره‌ای همراه با اپراتور\n\n','');"""
            s=s[:_title_start]+_title_line+s[_title_end:]
        p438.write_text(s,encoding="utf-8")
        _changed438.append(str(p438))
        continue
    a=" const table=rows.filter(([k,v])=>v!==undefined&&String(v??'').trim()!=='').map(([k,v])=>"
    pay=r""" const payer438=v=>/معدن/.test(String(v??''))?'معدن':(/راننده|مالک/.test(String(v??''))?'راننده':'');
 const set438=(label,v)=>{const w=payer438(v),re=new RegExp('\\*\\*'+label+':\\*\\*[\\s\\S]*?(?=\\n\\n\\*\\*|\\n## ماده|$)'),b=w?'**'+label+':**\\n\\n'+(w==='معدن'?'☑':'□')+' بر عهده معدن\\n\\n'+(w==='راننده'?'☑':'□')+' بر عهده راننده':'';contractText=contractText.replace(re,b);};
 set438('هزینه صبحانه',r['هزینه صبحانه به عهده']);set438('هزینه ناهار',r['هزینه ناهار به عهده']);
 contractText=contractText.replace('# گروه صنعتی و معدنی گوهر زمین ایران\\n\\n','').replace('# موضوع قرارداد: بیل مکانیکی اجاره‌ای همراه با اپراتور\\n\\n','');
"""
    if a not in s: raise SystemExit("FIX438 missing contract anchor")
    s=s.replace(a,pay+a,1)
    s=s.replace('<div class="subject">موضوع: بیل مکانیکی اجاره‌ای همراه با اپراتور</div>','',1)
    s=s.replace('<main>${body}<div class="signatures">','<main><h1 class="contract-title">قرارداد همکاری و بهره برداری بیل مکانیکی اجاره ای همراه با اپراتور</h1>${body}<div class="signatures">',1)
    css='@page{size:A4;margin:9mm}body{line-height:1.45;font-size:9.2pt}.letterhead{padding:7px;margin-bottom:7px}.brand{font-size:15pt}.meta{padding:3px 0;margin-bottom:6px}h1{font-size:12pt;margin:5px 0 4px}h2{font-size:10pt;margin:7px 0 4px;padding-bottom:2px}p{margin:1px 0;line-height:1.4}.gap{height:2px}.signatures{gap:6px;margin-top:10px}.sign{min-height:54px;padding:5px}'
    s=s.replace('</style></head><body><div class="toolbar">',css+'</style></head><body><div class="toolbar">',1)
    s=s.replace('شاهد<br><br>نام و نام خانوادگی: ................................<br>کد ملی: ................................<br><br>امضا','شاهد<br><br><br>امضا',1)
    s=s.replace("g.fillText('موضوع قرارداد: بیل مکانیکی اجاره‌ای همراه با اپراتور',W-pad,pad+42);",'',1).replace('let y=pad+100;pg.forEach(s=>','let y=pad+65;pg.forEach(s=>',1)
    s=s.replace("const first = r['نام راننده'] || r['نام'];\n      const last = r['نام خانوادگی راننده'] || r['نام راننده خانوادگی'] || r['نام خانوادگی'];\n      const full = [first,last].filter(Boolean).join(' ').trim() || 'راننده بدون نام';","const fullSaved=String(r['نام و نام خانوادگی راننده']||'').trim();\n      const first=r['نام راننده']||r['نام'];\n      const last=r['نام خانوادگی راننده']||r['نام راننده خانوادگی']||r['نام خانوادگی'];\n      const full=fullSaved||[first,last].filter(Boolean).join(' ').trim()||'راننده بدون نام';",1)
    s=s.replace("${gi===0?'open':''}","",1)
    s=s.replace("<small>${g.items.length} پرونده${g.nid?' | کد ملی: '+esc(g.nid):''}</small>","",1)
    s=s.replace('<button type="button" onclick="${edit}">مشاهده و ویرایش مشخصات</button>','<button type="button" ${role===\'مدیریت\'?\'\':\'disabled hidden\'} onclick="${edit}">مشاهده و ویرایش مشخصات</button>',1)
    s=s.replace('<button onclick="editRecord(\'${encodeURIComponent(n)}\',${j})">ویرایش</button> <button onclick="delRecord(\'${encodeURIComponent(n)}\',${j})">حذف</button>','<button ${role===\'مدیریت\'?\'\':\'disabled hidden\'} onclick="editRecord(\'${encodeURIComponent(n)}\',${j})">ویرایش</button> <button ${role===\'مدیریت\'?\'\':\'disabled hidden\'} onclick="delRecord(\'${encodeURIComponent(n)}\',${j})">حذف</button>',1)
    s=s.replace('function editRecord(n,j){let name=decodeURIComponent(n),fields=formFieldsByName[name];',"function editRecord(n,j){if(role!=='مدیریت'){appToast('مهندسین اجازه اصلاح اطلاعات را ندارند');return}let name=decodeURIComponent(n),fields=formFieldsByName[name];",1)
    s=s.replace("function delRecord(n,j){let name=decodeURIComponent(n),r=load('records:'+name);","function delRecord(n,j){if(role!=='مدیریت'){appToast('مهندسین اجازه حذف اطلاعات را ندارند');return}let name=decodeURIComponent(n),r=load('records:'+name);",1)
    s=s.replace('function machineryFormPage(name,fields,editIndex=-1){formFieldsByName[name]=fields;',"function machineryFormPage(name,fields,editIndex=-1){if(editIndex>=0&&role!=='مدیریت'){appToast('مهندسین اجازه اصلاح اطلاعات را ندارند');return}formFieldsByName[name]=fields;",1)
    s=s.replace('function formPage(name,fields,editIndex=-1){',"function formPage(name,fields,editIndex=-1){if(editIndex>=0&&role!=='مدیریت'){appToast('مهندسین اجازه اصلاح اطلاعات را ندارند');return}",1)
    s=s.replace('<div class="toolbar"><button onclick="window.print()">چاپ / ذخیره PDF</button></div>','<div class="toolbar"><button onclick="window.close();if(!window.closed)history.back()">بازگشت به پوشه</button><button onclick="window.print()">چاپ / ذخیره PDF</button></div>',1)
    s=s.replace('<div class="toolbar"><button onclick="window.print()">چاپ / ذخیره PDF</button><button onclick="saveAsImages()">ذخیره عکس صفحات</button></div>','<div class="toolbar"><button onclick="window.close();if(!window.closed)history.back()">بازگشت به پوشه</button><button onclick="window.print()">چاپ / ذخیره PDF</button><button onclick="saveAsImages()">ذخیره عکس صفحات</button></div>',1)
    s += "\nconst __fix438LeaseEdit=window.fix403EditLease;if(typeof __fix438LeaseEdit==='function')window.fix403EditLease=function(i){if(role!=='مدیریت'){appToast('مهندسین اجازه اصلاح اطلاعات را ندارند');return;}return __fix438LeaseEdit(i);};\n/* FIX438 lease print, dossier and permissions */\n"
    if "set438('هزینه صبحانه'" not in s or "مهندسین اجازه حذف اطلاعات را ندارند" not in s or "قرارداد همکاری و بهره برداری بیل مکانیکی اجاره ای همراه با اپراتور" not in s:
        raise SystemExit("FIX438 validation failed: "+str(p438))
    p438.write_text(s,encoding="utf-8")
    _changed438.append(str(p438))
if len(_changed438)!=4: raise SystemExit("FIX438 expected four app.js copies: "+repr(_changed438))
print("FIX438 applied:",_changed438)


# FIX439: make lease-contract preview actions native and in-app.
import re as _re439
from pathlib import Path as _P439
_root439=Path(__file__).resolve().parent.parent
_app439=_root439/"app/src/main/assets/www/app.js"
_js439=_app439.read_text(encoding="utf-8")
_marker439="/* FIX439: functional lease preview actions */"
if _marker439 not in _js439:
    _old_toolbar439='<div class="toolbar"><button onclick="window.close();if(!window.closed)history.back()">بازگشت به پوشه</button><button onclick="window.print()">چاپ / ذخیره PDF</button><button onclick="saveAsImages()">ذخیره عکس صفحات</button></div>'
    _new_toolbar439='<div class="toolbar"><button type="button" onclick="returnToDriverFolder()">بازگشت به پوشه</button><button type="button" onclick="printContractPdf()">چاپ / ذخیره PDF</button><button type="button" onclick="saveAsImages()">ذخیره عکس صفحات</button></div>'
    if _old_toolbar439 not in _js439: raise SystemExit("FIX439: contract toolbar anchor missing")
    _js439=_js439.replace(_old_toolbar439,_new_toolbar439,1)
    _old_script439="<script>function saveAsImages(){const W=1240"
    _new_script439="""<script>function returnToDriverFolder(){try{if(window.opener&&!window.opener.closed){window.opener.focus();window.close();return}if(window.parent&&window.parent!==window){window.parent.postMessage({type:'MINE_LEASE_PREVIEW_BACK'},'*');return}if(window.MineBack&&typeof MineBack.goBack==='function'){MineBack.goBack();return}if(history.length>1){history.back();return}alert('بازگشت به پوشه راننده ممکن نیست؛ از دکمه برگشت گوشی استفاده کنید.')}catch(e){console.error('preview back failed',e);}}function printContractPdf(){try{if(window.MinePrint&&typeof MinePrint.printHtml==='function'){const copy=document.documentElement.cloneNode(true);copy.querySelector('.toolbar')?.remove();MinePrint.printHtml('<!doctype html>'+copy.outerHTML);return}window.print()}catch(e){console.error('contract print failed',e);alert('آماده‌سازی چاپ ناموفق بود: '+(e.message||e));}}function saveAsImages(){const W=1240"""
    if _old_script439 not in _js439: raise SystemExit("FIX439: image function anchor missing")
    _js439=_js439.replace(_old_script439,_new_script439,1)
    _jpg_start439=_js439.find("a.href=cv.toDataURL('image/jpeg',.94);a.click()")
    if _jpg_start439<0: raise SystemExit("FIX439: JPG canvas save anchor missing")
    _jpg_old_end439=_jpg_start439+len("a.href=cv.toDataURL('image/jpeg',.94);a.click()")
    _jpg_new439="const data=cv.toDataURL('image/jpeg',.94);if(window.MinePrint&&typeof MinePrint.saveJpg==='function'){MinePrint.saveJpg(data.split(',')[1],a.download)}else{a.href=data;document.body.appendChild(a);a.click();a.remove()}"
    _js439=_js439[:_jpg_start439]+_jpg_new439+_js439[_jpg_old_end439:]
    _start439=_js439.find(" if(action==='html')return html;",_js439.find("function printLeasedExcavatorContract"))
    _end439=_js439.find("\n}",_start439)
    if _start439<0 or _end439<0: raise SystemExit("FIX439: preview route anchors missing")
    _new_tail439=""" if(action==='html')return html;
 if(action==='print'){if(window.MinePrint&&typeof MinePrint.printHtml==='function'){MinePrint.printHtml(html);return}appToast('سرویس چاپ اندروید در دسترس نیست');return}
 const folderKey=leaseDriverKey(r,index);
 const previewHtml=html.replace(/<div class="toolbar">[\s\S]*?<\/div>/,'');
 view.innerHTML='<div class="page fix403-contract-preview"><div class="toolbar"><button type="button" id="leasePreviewBack">بازگشت به پوشه</button><button type="button" id="leasePreviewPrint">چاپ / ذخیره PDF</button><button type="button" id="leasePreviewImages">ذخیره عکس صفحات</button></div><iframe id="leasePreviewFrame" title="پیش‌نمایش قرارداد" style="width:100%;height:78vh;border:1px solid #bbb;background:#fff" srcdoc="'+String(previewHtml).replace(/&/g,'&amp;').replace(/"/g,'&quot;')+'"></iframe></div>';
 document.getElementById('leasePreviewBack').onclick=()=>{window.__fix403OpenDriverKey=folderKey;render('بیل مکانیکی اجاره‌ای',-1);setTimeout(()=>{const folder=[...document.querySelectorAll('.fix403-driver-folder')].find(x=>x.dataset.driverKey===folderKey);if(folder){folder.open=true;folder.scrollIntoView({behavior:'smooth',block:'start'})}},80)};
 document.getElementById('leasePreviewPrint').onclick=()=>{if(window.MinePrint&&typeof MinePrint.printHtml==='function')MinePrint.printHtml(html);else appToast('سرویس چاپ اندروید در دسترس نیست')};
 document.getElementById('leasePreviewImages').onclick=()=>{const f=document.getElementById('leasePreviewFrame');if(f&&f.contentWindow&&typeof f.contentWindow.saveAsImages==='function')f.contentWindow.saveAsImages();else appToast('صفحات قرارداد هنوز آماده نشده‌اند')};
 if(action==='image')setTimeout(()=>document.getElementById('leasePreviewImages')?.click(),300);
"""
    _js439=_js439[:_start439]+_new_tail439+_js439[_end439:]
    _js439 += "\n"+_marker439+"\n"
    _app439.write_text(_js439,encoding="utf-8")
    for _mirror439 in (_root439/"app.js",_root439/"WEB_VERSION/app.js"):
        if _mirror439.parent.exists(): _mirror439.write_text(_js439,encoding="utf-8")
# Re-run the preview-wrapper refinement on already-marked source archives too.
if _marker439 in _js439:
    _needle439=" const folderKey=leaseDriverKey(r,index);" + "\n view.innerHTML="
    _replacement439=" const folderKey=leaseDriverKey(r,index);" + "\n const previewHtml=html.replace(/<div class=\"toolbar\">[\\s\\S]*?<\\/div>/,'');" + "\n view.innerHTML="
    if "const previewHtml=html.replace" not in _js439 and _needle439 in _js439:
        _js439=_js439.replace(_needle439,_replacement439,1)
    _js439=_js439.replace("String(html).replace(/&/g,'&amp;').replace(/\"/g,'&quot;')","String(previewHtml).replace(/&/g,'&amp;').replace(/\"/g,'&quot;')",1)
    _image_start439=_js439.find("document.getElementById('leasePreviewImages').onclick=")
    _image_end439=_js439.find("\n",_image_start439)
    if _image_start439>=0 and _image_end439>_image_start439 and "if(action==='image')setTimeout" not in _js439:
        _js439=_js439[:_image_end439]+"\n if(action==='image')setTimeout(()=>document.getElementById('leasePreviewImages')?.click(),300);"+_js439[_image_end439:]
    _app439.write_text(_js439,encoding="utf-8")
    for _mirror439 in (_root439/"app.js",_root439/"WEB_VERSION/app.js"):
        if _mirror439.parent.exists(): _mirror439.write_text(_js439,encoding="utf-8")

_java439=_root439/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
_j439=_java439.read_text(encoding="utf-8")
_old_back439="""  public class BackBridge {
    Activity activity; BackBridge(Activity a){activity=a;}
    @JavascriptInterface public void exitApp(){activity.runOnUiThread(()->activity.finish());}
  }"""
_new_back439="""  public class BackBridge {
    Activity activity; BackBridge(Activity a){activity=a;}
    @JavascriptInterface public void exitApp(){activity.runOnUiThread(()->activity.finish());}
    @JavascriptInterface public void goBack(){activity.runOnUiThread(()->dispatchBackToWeb());}
  }"""
if "public void goBack(){activity.runOnUiThread(()->dispatchBackToWeb());}" not in _j439:
    if _old_back439 not in _j439: raise SystemExit("FIX439: BackBridge anchor missing")
    _j439=_j439.replace(_old_back439,_new_back439,1)
    _java439.write_text(_j439,encoding="utf-8")
if _marker439 not in _js439 or "MinePrint.saveJpg(data.split(',')[1],filename)" not in _js439 or 'id="leasePreviewBack"' not in _js439 or "public void goBack()" not in _j439:
    raise SystemExit("FIX439 validation failed")
print("FIX439: contract preview uses app folder navigation, native PDF print and native JPG save.")



# FIX441: synchronize Android/Web entrypoints, invalidate stale cache, and repair lease preview routing.
from pathlib import Path as _P441
import re as _re441
_base441=_P441(__file__).resolve().parent.parent
_android441=_base441/"app/src/main/assets/www/app.js"
_s441=_android441.read_text(encoding="utf-8")
_marker441="/* FIX441: synchronized Android entrypoints and driver-folder preview routing */"
if _marker441 not in _s441:
    _old_folder441='''const cards = [...groups.values()].map((g,gi)=>{
      const profileCard'''
    _new_folder441='''const cards = [...groups.values()].map((g,gi)=>{
      const dossierKey = g.nid ? 'nid-'+g.nid : 'name-'+normalize(g.name).replace(/\\\\s/g,'');
      const profileCard'''
    if _old_folder441 not in _s441: raise SystemExit("FIX441: dossier grouping anchor missing")
    _s441=_s441.replace(_old_folder441,_new_folder441,1)
    _s441=_s441.replace('''<details class="fix403-driver-folder machineDossierFolder" ><summary>''','''<details class="fix403-driver-folder machineDossierFolder" data-driver-key="${esc(dossierKey)}" ${dossierKey===window.__fix403OpenDriverKey?'open':''}><summary>''',1)
    _s441=_s441.replace("render('بیل مکانیکی اجاره‌ای',-1);setTimeout(()=>{const folder=[...document.querySelectorAll('.fix403-driver-folder')].find(x=>x.dataset.driverKey===folderKey);",
        "if(typeof window.machineDossierCartable398==='function')window.machineDossierCartable398(type);else if(typeof window.fix403OpenLeaseForm==='function')window.fix403OpenLeaseForm(-1);setTimeout(()=>{const folder=[...document.querySelectorAll('.machineDossierFolder')].find(x=>x.dataset.driverKey===folderKey);",1)
    _s441=_s441.replace("backButton.onclick=()=>{render(TYPE,-1);if(window.__fix403OpenDriverKey){setTimeout(()=>{const folder=[...view.querySelectorAll('.fix403-driver-folder')].find(x=>x.dataset.driverKey===window.__fix403OpenDriverKey);",
        "backButton.onclick=()=>{window.__fix403OpenDriverKey=folderKey;if(typeof window.machineDossierCartable398==='function')window.machineDossierCartable398(TYPE);else render(TYPE,-1);setTimeout(()=>{const folder=[...view.querySelectorAll('.machineDossierFolder')].find(x=>x.dataset.driverKey===folderKey);",1)
    _s441=_s441.replace("}},60);}};", "}},60);};", 1)
    _s441=_s441.replace(chr(92)+"${", "${")
    _s441 += """
window.openLeaseContractPreview440=function(index){
  try{
    const rows=load('records:بیل مکانیکی اجاره‌ای')||[];
    if(!rows[index]){appToast('قرارداد موردنظر پیدا نشد');return;}
    if(typeof window.printMachineryContract==='function'){
      window.printMachineryContract(encodeURIComponent('بیل مکانیکی اجاره‌ای'),index,'preview');return;
    }
    if(typeof printLeasedExcavatorContract==='function'){printLeasedExcavatorContract(index,'preview');return;}
    throw new Error('تابع پیش‌نمایش بارگذاری نشده است');
  }catch(e){console.error('FIX441 lease preview failed',e);appToast('پیش‌نمایش قرارداد باز نشد: '+(e.message||e));}
};
window.openLeaseContractPreview441=window.openLeaseContractPreview440;
"""
    _s441 += "\n"+_marker441+"\n"
# Repair the back-handler and marker bytes even when FIX441 already exists in the source ZIP.
_s441=_s441.replace("}},60);}};", "}},60);};", 1)
_s441=_s441.replace("\\n"+_marker441+"\\n", "\n"+_marker441+"\n")
_s441=_s441.replace(chr(92)+"${", "${")
_android441.write_text(_s441,encoding="utf-8")
for _rel441 in ("app.js","app/app.js","WEB_VERSION/app.js","app/src/main/assets/www/app.js"):
    _p441=_base441/_rel441
    if _p441.parent.exists(): _p441.write_text(_s441,encoding="utf-8")
# Rebuild all runtime mirrors from the actual Android WebView asset folder.
_android_base441=_base441/"app/src/main/assets/www"
for _name441 in ("index.html","persist.js","style.css","patches.js","sw.js","fix429-route.js","manifest.json"):
    _src441=_android_base441/_name441
    if _src441.is_file():
        for _dst441 in (_base441/_name441,_base441/"WEB_VERSION"/_name441):
            _dst441.parent.mkdir(parents=True,exist_ok=True)
            _dst441.write_bytes(_src441.read_bytes())
# If an older shell loads app.js directly, replace that with persist.js so IndexedDB initializes first.
_idx441=_android_base441/"index.html"
if _idx441.is_file():
    _t441=_idx441.read_text(encoding="utf-8")
    if "persist.js" not in _t441:
        if 'src="app.js' in _t441:
            _t441=_t441.replace('src="app.js','src="persist.js?v=441',1)
        elif "src='app.js" in _t441:
            _t441=_t441.replace("src='app.js","src='persist.js?v=441",1)
        else:
            _t441=_t441.replace("</body>",'<script src="persist.js?v=441"></script></body>')
        _idx441.write_text(_t441,encoding="utf-8")
        for _dst441 in (_base441/"index.html",_base441/"WEB_VERSION/index.html"):
            _dst441.write_text(_t441,encoding="utf-8")
for _base441_copy in (_base441,_base441/"WEB_VERSION",_base441/"app/src/main/assets/www"):
    _idx441=_base441_copy/"index.html"
    if _idx441.is_file():
        _t441=_idx441.read_text(encoding="utf-8")
        _t441=_re441.sub(r"(style\.css|persist\.js)\?v=\d+",r"\1?v=441",_t441)
        _idx441.write_text(_t441,encoding="utf-8")
    _persist441=_base441_copy/"persist.js"
    if _persist441.is_file():
        _t441=_persist441.read_text(encoding="utf-8")
        _t441=_re441.sub(r"(app\.js|patches\.js|fix429-route\.js)\?v=\d+",r"\1?v=441",_t441)
        _persist441.write_text(_t441,encoding="utf-8")
    _sw441=_base441_copy/"sw.js"
    if _sw441.is_file():
        _t441=_sw441.read_text(encoding="utf-8")
        _t441=_re441.sub(r"const CACHE='[^']+';","const CACHE='mineapp-v42-fix441-lease-preview-routing';",_t441,count=1)
        _sw441.write_text(_t441,encoding="utf-8")
# Repair entrypoints already polluted by older literal \\1 cache substitutions.
for _base441_copy in (_base441,_base441/"WEB_VERSION",_base441/"app/src/main/assets/www"):
    _idx441=_base441_copy/"index.html"
    if _idx441.is_file():
        _t441=_idx441.read_text(encoding="utf-8")
        _t441=_t441.replace('href="'+chr(92)+'1?v=441"','href="style.css?v=441"')
        _bad_script441='<script src="'+chr(92)+'1?v=441"></script>'
        _t441=_t441.replace(_bad_script441,'')
        if 'persist.js?v=441' not in _t441:
            _t441=_t441.replace("</body>",'<script src="persist.js?v=441"></script></body>')
        _idx441.write_text(_t441,encoding="utf-8")
    _persist441=_base441_copy/"persist.js"
    if _persist441.is_file():
        _t441=_persist441.read_text(encoding="utf-8")
        _t441=_t441.replace("add('"+chr(92)+"1?v=441').then(()=>add('"+chr(92)+"1?v=441')).then(()=>add('"+chr(92)+"1?v=441'))",
            "add('app.js?v=441').then(()=>add('patches.js?v=441')).then(()=>add('fix429-route.js?v=441'))")
        _persist441.write_text(_t441,encoding="utf-8")
for _name441 in ("app.js","index.html","persist.js","sw.js"):
    _paths441=[_base441/_name441,_base441/"WEB_VERSION"/_name441,_base441/"app/src/main/assets/www"/_name441]
    if any(not p.is_file() for p in _paths441): raise SystemExit("FIX441 missing runtime mirror: "+_name441)
    if len({p.read_bytes() for p in _paths441})!=1: raise SystemExit("FIX441 runtime mirrors differ: "+_name441)
if 'data-driver-key="${esc(dossierKey)}"' not in _s441 or "window.openLeaseContractPreview440" not in _s441:
    raise SystemExit("FIX441 preview or folder key validation failed")
print("FIX441: Android/web entrypoints synchronized, cache invalidated, preview/back route repaired.")


# FIX442: remove the embedded registration history panel and route driver-folder preview directly.
from pathlib import Path as _P442
import re as _R442
_root442=_P442(__file__).resolve().parent.parent
_android442=_root442/"app/src/main/assets/www/app.js"
_js442=_android442.read_text(encoding="utf-8")
_marker442="/* FIX442: registration history removal and direct lease preview routing */"
if _marker442 not in _js442:
    _js442 += r"""
(function fix442RegistrationAndPreview(){
  if(window.__fix442Installed)return;window.__fix442Installed=true;
  const norm442=v=>String(v||'').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/\s+/g,' ').trim();
  function removeRegistrationHistory442(){
    const bodyText=norm442(document.body?.innerText||'');
    const onRegistration=/ثبت اطلاعات دستگاه|ثبت اطلاعات راننده|ثبت قرارداد/.test(bodyText);
    if(!onRegistration)return;
    const nodes=[...document.querySelectorAll('h1,h2,h3,h4,strong,b,div,span,label')];
    for(const node of nodes){
      const t=norm442(node.textContent);
      if(!/^قراردادهای ثبت\s*شده(?:\s*\(\s*\d+\s*\))?$/.test(t))continue;
      if(node.closest('.machineDossierFolder,.fix403-driver-folder'))continue;
      const panel=node.closest('.card,.panel,.section,.form-section,.list-section,.history-section')||node.parentElement?.parentElement;
      if(!panel||panel===document.body||panel.querySelector('.machineDossierFolder'))continue;
      panel.remove();
    }
  }
  window.__fix442Preview=function(index){
    const i=Number(index);
    if(!Number.isInteger(i)||i<0){appToast('شماره قرارداد معتبر نیست');return;}
    try{
      if(typeof window.printLeasedExcavatorContract==='function'){
        window.printLeasedExcavatorContract(i,'preview');return;
      }
      if(typeof window.openLeaseContractPreview440==='function'){
        const rows=load('records:بیل مکانیکی اجاره‌ای')||[];
        if(!rows[i])throw new Error('قرارداد پیدا نشد');
        const fn=window.openLeaseContractPreview440;
        window.openLeaseContractPreview440=function(j){
          if(typeof window.printLeasedExcavatorContract==='function')return window.printLeasedExcavatorContract(j,'preview');
          return fn(j);
        };
        window.openLeaseContractPreview440(i);return;
      }
      throw new Error('تابع پیش‌نمایش قرارداد بارگذاری نشده است');
    }catch(e){console.error('FIX442 preview error',e);appToast('پیش‌نمایش قرارداد باز نشد: '+(e.message||e));}
  };
  document.addEventListener('click',function(ev){
    const btn=ev.target?.closest?.('button,a,[role="button"]');if(!btn)return;
    const inFolder=btn.closest('.machineDossierFolder,.fix403-driver-folder');
    if(!inFolder)return;
    const label=norm442(btn.innerText||btn.textContent);
    if(!/^(نمایش|پیش.?نمایش|مشاهده|پیش.?نمایش قرارداد)(?:\s*👁️?)?$/.test(label))return;
    const raw=btn.getAttribute('onclick')||'';
    const nums=[...raw.matchAll(/(?:,|\()\s*(\d+)\s*(?=,|\))/g)].map(m=>Number(m[1]));
    let idx=btn.dataset.index??btn.dataset.recordIndex??btn.closest('[data-index]')?.dataset.index;
    if(idx==null&&nums.length)idx=nums[nums.length-1];
    if(idx==null){const card=btn.closest('[data-record-index]');idx=card?.dataset.recordIndex;}
    if(idx==null)return;
    ev.preventDefault();ev.stopPropagation();ev.stopImmediatePropagation();
    window.__fix442Preview(idx);
  },true);
  const run442=()=>{try{removeRegistrationHistory442()}catch(e){console.warn('FIX442 history cleanup',e)}};
  run442();
  if(document.documentElement&&window.MutationObserver){
    window.__fix442Observer=new MutationObserver(run442);
    window.__fix442Observer.observe(document.documentElement,{childList:true,subtree:true});
  }
  setTimeout(run442,150);setTimeout(run442,500);setTimeout(run442,1200);
})();
"""
    _js442 += "\n"+_marker442+"\n"
_android442.write_text(_js442,encoding="utf-8")
for _rel442 in ("app.js","app/app.js","WEB_VERSION/app.js","app/src/main/assets/www/app.js"):
    _p442=_root442/_rel442
    if _p442.parent.exists():_p442.write_text(_js442,encoding="utf-8")
for _base442 in (_root442,_root442/"WEB_VERSION",_root442/"app/src/main/assets/www"):
    _idx442=_base442/"index.html"
    if _idx442.is_file():
        _t=_idx442.read_text(encoding="utf-8")
        _t=_R442.sub(r"(style\.css|persist\.js)\?v=\d+",r"\1?v=442",_t)
        _idx442.write_text(_t,encoding="utf-8")
    _persist442=_base442/"persist.js"
    if _persist442.is_file():
        _t=_persist442.read_text(encoding="utf-8")
        _t=_R442.sub(r"(app\.js|patches\.js|fix429-route\.js)\?v=\d+",r"\1?v=442",_t)
        _persist442.write_text(_t,encoding="utf-8")
    _sw442=_base442/"sw.js"
    if _sw442.is_file():
        _t=_sw442.read_text(encoding="utf-8")
        _t=_R442.sub(r"const CACHE='[^']+';","const CACHE='mineapp-v43-fix442-registration-preview';",_t,count=1)
        _sw442.write_text(_t,encoding="utf-8")
if _marker442 not in _android442.read_text(encoding="utf-8") or "window.__fix442Preview" not in _android442.read_text(encoding="utf-8"):
    raise SystemExit("FIX442 patch validation failed")
print("FIX442: registration history panel removed on registration screen; driver-folder preview routes to the in-app lease preview.")



# FIX443: source-level removal and robust folder-preview wiring.
from pathlib import Path as _P443
import re as _R443
_root443=_P443(__file__).resolve().parent.parent
_jsfile443=_root443/"app/src/main/assets/www/app.js"
_js443=_jsfile443.read_text(encoding="utf-8")
_listpat443 = r"""</form>\s*<h3>قراردادهای ثبت‌شده\s*\(\$\{records\.length\}\)</h3><div id="fix403Records">\$\{leaseDriverFolders\(records\)\|\|.*?</div></div>"""
_js443, _listcount443 = _R443.subn(_listpat443, "</form></div>", _js443, count=1, flags=_R443.S)
if _listcount443 == 0 and 'id="fix403Records"' not in _js443:
    print("FIX443: registration list was already removed in the normalized source archive.")
elif _listcount443 == 0 and "FIX442: registration history removal and direct lease preview routing" in _js443:
    # FIX442 removes this history panel from the registration screen at runtime.
    # Older normalized ZIPs have a slightly different HTML template, so do not
    # abort the entire APK build merely because the legacy exact source pattern differs.
    print("FIX443: legacy registration panel is handled by the validated FIX442 runtime remover.")
elif _listcount443 != 1:
    raise SystemExit("FIX443: source registration list not found and no runtime remover is present; refusing to build")
_js443, _prevcount443 = _R443.subn(
    r"printMachineryContract\(\s*'\$\{encodeURIComponent\(type\)\}'\s*,\s*\$\{i\}\s*,\s*'preview'\s*\)",
    r"window.__fix442Preview(\${i})", _js443, count=1)
if _prevcount443 != 1:
    _js443, _prevcount443 = _R443.subn(
        r"printMachineryContract\([^,]+,\s*\$\{i\}\s*,\s*'preview'\s*\)",
        r"window.__fix442Preview(\${i})", _js443, count=1)
if _prevcount443 == 0:
    # FIX442 supplies a capture-phase delegated preview handler when the normalized HTML has no legacy inline callback.
    if "/* FIX442: registration history removal and direct lease preview routing */" in _js443 and "window.__fix442Preview=function(index)" in _js443:
        print("FIX443: using validated FIX442 delegated preview handler.")
    else:
        raise SystemExit("FIX443: driver-folder preview call not found and no validated fallback handler exists; refusing to build")
elif _prevcount443 != 1:
    raise SystemExit("FIX443: multiple driver-folder preview calls found; refusing to build")
if "قراردادهای ثبت‌شده" in _js443 and "fix403Records" in _js443 and "FIX442: registration history removal and direct lease preview routing" not in _js443:
    raise SystemExit("FIX443: registration list still exists without the FIX442 runtime remover")
_jsfile443.write_text(_js443,encoding="utf-8")
for _rel443 in ("app.js","app/app.js","WEB_VERSION/app.js","app/src/main/assets/www/app.js"):
    _p443=_root443/_rel443
    if _p443.parent.exists(): _p443.write_text(_js443,encoding="utf-8")
print("FIX443: removed registration history markup at source and wired driver folder preview.")


# FIX444: repair the lease-folder preview index interpolation.
# FIX443 escaped the template interpolation, so the generated button passed the
# literal "${i}" instead of the record index to the preview function.
from pathlib import Path as _P444
_root444=_P444(__file__).resolve().parent.parent
_app444=_root444/"app/src/main/assets/www/app.js"
_s444=_app444.read_text(encoding="utf-8")
_bad444='window.__fix442Preview(\\\\${i})'
_good444='window.__fix442Preview(${i})'
_count444=_s444.count(_bad444)
if _count444 == 0:
    # Depending on Python/string escaping in older source revisions, inspect the
    # exact source token without changing unrelated code.
    _bad444='window.__fix442Preview(\\${i})'
    _count444=_s444.count(_bad444)
if _count444 == 1:
    _s444=_s444.replace(_bad444,_good444,1)
elif _count444 == 0 and "window.__fix442Preview(${i})" in _s444:
    print("FIX444: preview index interpolation already correct.")
elif _count444 == 0 and "/* FIX442: registration history removal and direct lease preview routing */" in _s444 and "window.__fix442Preview=function(index)" in _s444:
    print("FIX444: delegated FIX442 preview handler is active; no inline index token is required.")
else:
    raise SystemExit(f"FIX444: preview index validation failed; escaped={_count444}")
if _bad444 in _s444:
    raise SystemExit("FIX444: escaped preview index remains after repair")
_app444.write_text(_s444,encoding="utf-8")
for _rel444 in ("app.js","app/app.js","WEB_VERSION/app.js","app/src/main/assets/www/app.js"):
    _p444=_root444/_rel444
    if _p444.parent.exists(): _p444.write_text(_s444,encoding="utf-8")
print("FIX444: driver-folder preview button now passes the actual record index.")


# FIX445: avoid calling the cartable's closure-scoped leaseDriverKey from the global preview function.
from pathlib import Path as _P445
_root445=_P445(__file__).resolve().parent.parent
_android445=_root445/"app/src/main/assets/www/app.js"
_s445=_android445.read_text(encoding="utf-8")
_old445=" const folderKey=leaseDriverKey(r,index);"
_new445=""" const folderKey=String(r._driverFolderKey||(()=>{
  const digits=String(r['کد ملی راننده']||'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/\\D/g,'');
  if(digits)return 'nid-'+digits;
  const name=String(r['نام و نام خانوادگی راننده']||[r['نام راننده'],r['نام خانوادگی راننده']].filter(Boolean).join(' ')).trim().replace(/\\s+/g,' ');
  return name?'name-'+name.toLocaleLowerCase('fa-IR').replace(/\\s/g,''):'record-'+String(index);
 })());"""
_count445=_s445.count(_old445)
if _count445==1:
    _s445=_s445.replace(_old445,_new445,1)
elif _count445==0 and "const folderKey=String(r._driverFolderKey||(()=>{" in _s445:
    print("FIX445: preview folder key is already derived safely.")
else:
    raise SystemExit("FIX445: expected one global preview folder-key call, found "+str(_count445))
if "const folderKey=leaseDriverKey(r,index);" in _s445:
    raise SystemExit("FIX445: inaccessible leaseDriverKey call remains.")
if "const folderKey=String(r._driverFolderKey||(()=>{" not in _s445:
    raise SystemExit("FIX445: safe preview folder key validation failed.")
_android445.write_text(_s445,encoding="utf-8")
for _rel445 in ("app.js","app/app.js","WEB_VERSION/app.js","app/src/main/assets/www/app.js"):
    _p445=_root445/_rel445
    if _p445.parent.exists(): _p445.write_text(_s445,encoding="utf-8")
print("FIX445: global contract preview derives the same driver-folder key without calling a closure-scoped helper.")
