from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parent.parent
RUNTIME_FILES = [
    ROOT / 'app.js',
    ROOT / 'app/app.js',
    ROOT / 'WEB_VERSION/app.js',
    ROOT / 'app/src/main/assets/www/app.js',
]
OLD_FIELDS = "let fields=['معدن','کد پرسنلی','نام','نام خانوادگی','نام پدر','کد ملی','شماره تلفن','شماره تماس اضطراری','آدرس','سمت','تخصص','تاریخ استخدام شمسی','وضعیت استخدام','نوع توافق (ماهانه / روزانه / ساعتی)','مبلغ توافقی','مزایا','کسورات','شماره حساب / شبا','توضیحات','بارگذاری قرارداد','بارگذاری مدارک','امضاء'];"
NEW_FIELDS = "let fields=kind==='مهندسین'?['معدن','کد پرسنلی','نام','نام خانوادگی','نام پدر','کد ملی','شماره تلفن','شماره تماس اضطراری','آدرس','سمت','تخصص','تاریخ استخدام شمسی','وضعیت استخدام','نوع توافق (ماهانه / روزانه / ساعتی)','مبلغ توافقی','مزایا','کسورات','شماره حساب / شبا','توضیحات','بارگذاری قرارداد','بارگذاری مدارک','امضاء']:['نام','نام خانوادگی','شماره تلفن','کد ملی','آدرس','نوع توافق','مبلغ توافقی','توضیحات','امضاء'];"
REFINED_FIELDS = "let fields=kind==='مهندسین'?['معدن','کد پرسنلی','نام و نام خانوادگی','نام پدر','کد ملی','شماره تلفن','شماره تماس اضطراری','آدرس','سمت','تخصص','تاریخ استخدام شمسی','وضعیت استخدام','نوع توافق','مبلغ توافقی','مزایا','کسورات','شماره حساب / شبا','متن قرارداد','بارگذاری مدارک','امضاء']:['نام و نام خانوادگی','شماره تلفن','کد ملی','آدرس','نوع توافق','مبلغ توافقی','توضیحات','امضاء'];"
OLD_FORM = "${fields.map(f=>fieldHTML(f)).join('')}${coordinateFieldsHTML('formGeo')}"
NEW_FORM = "${fields.map(f=>fieldHTML(f)).join('')}${name==='کارمندان'?'':coordinateFieldsHTML('formGeo')}"
OLD_MONEY = r'''if(f==='معدن'){let mines=load('mines');return `<label>${esc(f)}</label><select name="${esc(f)}"><option value="">انتخاب معدن</option>${mines.map(m=>`<option>${esc(m.title)}</option>`).join('')}</select>`}'''
NEW_MONEY = r'''if(f==='نوع توافق'){return `<label>${esc(f)}</label><select name="نوع توافق" required><option value="">انتخاب نوع توافق</option><option value="ماهانه">ماهانه</option><option value="روزانه">روزانه</option><option value="ساعتی">ساعتی</option></select>`}if(f==='معدن'){let mines=load('mines');return `<label>${esc(f)}</label><select name="${esc(f)}"><option value="">انتخاب معدن</option>${mines.map(m=>`<option>${esc(m.title)}</option>`).join('')}</select>`}'''
OLD_SAVE = "if(editing){for(const [key,val] of Object.entries(editing))if(val&&typeof val==='object'&&val.data&&!r[key])r[key]=val;r._date=editing._date||new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});records[editIndex]=r}"
NEW_SAVE = "if(editing){for(const [key,val] of Object.entries(editing)){if(val&&typeof val==='object'&&val.data&&!r[key])r[key]=val;if(name==='کارمندان'&&!Object.prototype.hasOwnProperty.call(r,key))r[key]=val}r._date=editing._date||new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});records[editIndex]=r}"

for path in RUNTIME_FILES:
    if not path.is_file():
        raise SystemExit(f'Missing runtime mirror: {path}')
    source = path.read_text(encoding='utf-8')
    start = source.find("function personnelPage(kind,editIndex=-1){")
    end = source.find("function deleteEngineer(i)", start)
    if start < 0 or end < 0:
        raise SystemExit(f'Personnel module block not found in {path}')
    block = source[start:end]
    if OLD_FIELDS in block:
        block = block.replace(OLD_FIELDS, NEW_FIELDS, 1)
    elif NEW_FIELDS not in block and REFINED_FIELDS not in block:
        raise SystemExit(f'Unexpected personnel fields; refusing to overwrite {path}')
    source = source[:start] + block + source[end:]
    if OLD_FORM in source:
        source = source.replace(OLD_FORM, NEW_FORM, 1)
    elif NEW_FORM not in source:
        raise SystemExit(f'Generic form markup anchor not found in {path}')
    if OLD_MONEY in source:
        source = source.replace(OLD_MONEY, NEW_MONEY, 1)
    elif "if(f==='نوع توافق')" not in source:
        raise SystemExit(f'Field renderer anchor not found in {path}')
    if OLD_SAVE in source:
        source = source.replace(OLD_SAVE, NEW_SAVE, 1)
    elif NEW_SAVE not in source:
        raise SystemExit(f'Employee edit-preservation anchor not found in {path}')
    if "fields.push('نام کاربری مهندس','رمز ورود مهندس')" not in source:
        raise SystemExit(f'Engineer account fields missing after patch in {path}')
    expected = "['نام','نام خانوادگی','شماره تلفن','کد ملی','آدرس','نوع توافق','مبلغ توافقی','توضیحات','امضاء']"
    refined_expected = "['نام و نام خانوادگی','شماره تلفن','کد ملی','آدرس','نوع توافق','مبلغ توافقی','توضیحات','امضاء']"
    if (expected not in source and refined_expected not in source) or NEW_FORM not in source:
        raise SystemExit(f'Employee form validation failed in {path}')
    path.write_text(source, encoding='utf-8')
    print(f'Patched {path.relative_to(ROOT)}')

hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in RUNTIME_FILES}
if len(hashes) != 1:
    raise SystemExit('Runtime app.js mirrors are not synchronized')
print('Employee module patch complete; engineer registration implementation retained.')
