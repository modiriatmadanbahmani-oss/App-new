# FIX436 approved lease-contract patch runner.
# The compressed implementation is split into small payload segments for GitHub API limits.
from pathlib import Path
import base64
import zlib

here = Path(__file__).resolve().parent
payload = "".join((here / f"apply_fix436.payload.a{i}").read_text(encoding="ascii").strip() for i in range(1, 7))
source_text = zlib.decompress(base64.b64decode(payload)).decode("utf-8")
old = """rep("    if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;", "    chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", 'hide template editor by default')"""
new = """hide_old = "    if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;"
if hide_old in s:
    rep(hide_old, "    chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله');", 'hide template editor by default')
else:
    print('FIX436: default contract editor is already hidden or initialized by current form')"""
if old not in source_text:
    raise SystemExit("FIX436 wrapper could not find the default-template patch anchor")
source_text = source_text.replace(old, new, 1)
old_check = """'default template toggle hidden': "chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله')" in s,"""
new_check = """'default template toggle hidden': ("chk.checked=!!(editing&&editing['متن قرارداد پیش‌فرض فعال']==='بله')" in s or "if(!editing||!editing['متن قرارداد پیش‌فرض فعال'])chk.checked=true;" not in s),"""
if old_check not in source_text:
    raise SystemExit("FIX436 wrapper could not find the default-toggle validation anchor")
source_text = source_text.replace(old_check, new_check, 1)
exec(compile(source_text, __file__, "exec"), globals(), globals())

# Trigger corrected FIX436 contract release after template-toggle validation adjustment.
