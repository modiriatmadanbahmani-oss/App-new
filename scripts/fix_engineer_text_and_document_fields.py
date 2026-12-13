from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    ROOT / "app.js",
    ROOT / "app/app.js",
    ROOT / "WEB_VERSION/app.js",
    ROOT / "app/src/main/assets/www/app.js",
]
source = FILES[0].read_text(encoding="utf-8")
needle = "function fieldHTML(f){\n if(f==='وضعیت مالکیت بیل مکانیکی')"
controls = """function fieldHTML(f){
 if(f==='متن قرارداد')return `<label>متن قرارداد</label><textarea name="متن قرارداد" rows="12" placeholder="متن کامل قرارداد مهندس را اینجا وارد کنید"></textarea>`;
 if(f==='بارگذاری مدارک')return `<label>انتخاب فایل مدارک مهندس</label><input name="بارگذاری مدارک" type="file" accept="image/*,application/pdf"><small>فایل انتخاب‌شده ذخیره می‌شود و از فهرست مهندسین قابل پیش‌نمایش و چاپ است.</small>`;
 if(f==='وضعیت مالکیت بیل مکانیکی')"""
expected = [
    "if(f==='متن قرارداد')return",
    "if(f==='بارگذاری مدارک')return",
    'name="بارگذاری مدارک" type="file" accept="image/*,application/pdf"',
]
if not all(token in source for token in expected):
    count = source.count(needle)
    if count != 1:
        raise SystemExit(f"fieldHTML anchor expected once, found {count}")
    source = source.replace(needle, controls, 1)
for token in expected:
    if token not in source:
        raise SystemExit(f"Engineer field control validation failed: {token}")
for path in FILES:
    path.write_text(source, encoding="utf-8")
hashes = {hashlib.sha256(path.read_bytes()).hexdigest() for path in FILES}
if len(hashes) != 1:
    raise SystemExit("app.js runtime mirrors are not synchronized")
print("Engineer contract textarea and document file picker validated in all runtime mirrors.")
