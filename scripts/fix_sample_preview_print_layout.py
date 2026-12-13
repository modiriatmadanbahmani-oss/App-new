#!/usr/bin/env python3
from pathlib import Path
import re, hashlib

roots = [Path("app.js"), Path("WEB_VERSION/app.js"), Path("app/src/main/assets/www/app.js")]
sample_css = """<style>
@page{size:A4;margin:8mm}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{font:9pt/1.35 Tahoma,Arial;direction:rtl;color:#17231e}
.sheet{border:1px solid #87978f;padding:5mm;min-height:0;width:100%;margin:0 auto}
.brand{text-align:center;font-size:13pt;font-weight:bold;border-bottom:2px solid #315344;padding:5px;margin-bottom:7px}
.title{text-align:center;font-size:11pt;font-weight:bold;margin:7px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:5px 7px}
.f{border:1px solid #aab8b0;padding:4px;min-height:27px;overflow-wrap:anywhere;break-inside:avoid;font-size:8.5pt}
.f b{display:block;color:#385448;font-size:8pt}
.full{grid-column:1/-1}
.photos{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:8px;break-inside:avoid;page-break-inside:avoid}
.photo{text-align:center;border:1px solid #87978f;padding:5px;break-inside:avoid}
.photo img,.empty{width:100%;height:34mm;object-fit:contain}
.empty{display:grid;place-items:center;color:#888}
.sign{text-align:left;margin-top:9px;border-top:1px solid #aaa;padding-top:5px;font-size:8.5pt}
@media screen{body{max-width:none;margin:0;padding:8px;background:#eee}.sheet{width:100%;max-width:210mm;background:white;box-shadow:0 2px 10px #aaa;margin:0 auto}}
@media screen and (max-width:700px){.grid{grid-template-columns:1fr}.photos{grid-template-columns:1fr}.photo img,.empty{height:145px}.sheet{padding:10px}.brand{font-size:12pt}}
@media print{html,body{width:100%;margin:0;padding:0;background:#fff}.sheet{width:100%;max-width:none;border:0;padding:0;box-shadow:none}.grid{grid-template-columns:1fr 1fr}.photos{grid-template-columns:1fr 1fr}.photo img,.empty{height:34mm}.f,.photo{break-inside:avoid;page-break-inside:avoid}}
</style>"""
follow_css = """<style>
@page{size:A4;margin:9mm}
*{box-sizing:border-box}
body{font:10pt/1.5 Tahoma,Arial;direction:rtl;color:#17231e;margin:0}
.brand{text-align:center;font-size:14pt;font-weight:bold;border-bottom:2px solid #315344;padding:8px;margin-bottom:10px}
.title{text-align:center;font-size:12pt;font-weight:bold;margin:10px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:7px}
.f{border:1px solid #aab8b0;padding:7px;overflow-wrap:anywhere;break-inside:avoid}
.f b{display:block;color:#385448}
.full{grid-column:1/-1}
.lab{text-align:center;border:1px solid #aaa;margin-top:12px;padding:9px;break-inside:avoid;page-break-inside:avoid}
.lab img{max-width:100%;max-height:105mm;object-fit:contain}
.sign{margin-top:16px;text-align:left;border-top:1px solid #aaa;padding-top:8px}
@media screen{body{max-width:none;margin:0;padding:8px;background:#eee}.brand,.title,.grid,.lab,.sign{max-width:210mm;margin-left:auto;margin-right:auto}}
@media screen and (max-width:700px){.grid{grid-template-columns:1fr}.lab img{max-height:55vh}}
@media print{html,body{margin:0;padding:0;background:#fff}.grid{grid-template-columns:1fr 1fr}.lab img{max-height:105mm}}
</style>"""
for p in roots:
    if not p.exists():
        raise SystemExit(f"Missing source mirror: {p}")
    s = p.read_text(encoding="utf-8")
    old = s
    pat = r"(function fix432SampleHtml\(x\)\{.*?)(<style>.*?</style>)"
    s, n1 = re.subn(pat, lambda m: m.group(1)+sample_css, s, count=1, flags=re.S)
    if n1 != 1:
        raise SystemExit(f"Could not locate sample A4 stylesheet in {p}")
    pat2 = r"(function fix432FollowHtml\(x,s\)\{.*?)(<style>.*?</style>)"
    s, n2 = re.subn(pat2, lambda m: m.group(1)+follow_css, s, count=1, flags=re.S)
    if n2 != 1:
        raise SystemExit(f"Could not locate follow-up A4 stylesheet in {p}")
    # Make preview frames scrollable and responsive instead of forcing a fixed 880px canvas.
    s = s.replace('style="width:100%;height:880px;border:1px solid #aaa;background:white"', 'scrolling="yes" style="display:block;width:100%;height:75vh;min-height:520px;max-height:900px;border:1px solid #aaa;background:white"')
    s = s.replace('style="width:100%;height:880px;border:1px solid #aaa"', 'scrolling="yes" style="display:block;width:100%;height:75vh;min-height:520px;max-height:900px;border:1px solid #aaa"')
    s = s.replace('style="width:100%;height:850px;border:1px solid #aaa"', 'scrolling="yes" style="display:block;width:100%;height:75vh;min-height:520px;max-height:900px;border:1px solid #aaa"')
    # Avoid srcdoc attribute escaping issues; write the HTML into the frame document directly.
    old_detail = 'function fix432Detail(code){let x=fix432S().find(y=>y[\'کد نمونه\']===decodeURIComponent(code));if(!x)return samplePage();window._fxSamplePending=x;view.innerHTML=`<div class="page"><button class="back" onclick="samplePage()">بازگشت</button><h2>پیش‌نمایش نمونه ${esc(x[\'کد نمونه\'])}</h2><iframe title="فرم نمونه A4" scrolling="yes" style="display:block;width:100%;height:75vh;min-height:520px;max-height:900px;border:1px solid #aaa" srcdoc="${esc(fix432SampleHtml(x))}"></iframe><button onclick="fix432Print(fix432SampleHtml(window._fxSamplePending))">چاپ / PDF</button></div>`}'
    new_detail = 'function fix432Detail(code){let x=fix432S().find(y=>y[\'کد نمونه\']===decodeURIComponent(code));if(!x)return samplePage();window._fxSamplePending=x;view.innerHTML=`<div class="page"><button class="back" onclick="samplePage()">بازگشت</button><h2>پیش‌نمایش نمونه ${esc(x[\'کد نمونه\'])}</h2><iframe id="fxDetailFrame" title="فرم نمونه A4" scrolling="yes" style="display:block;width:100%;height:75vh;min-height:520px;max-height:900px;border:1px solid #aaa"></iframe><button onclick="fix432Print(fix432SampleHtml(window._fxSamplePending))">چاپ / PDF</button></div>`;let d=document.getElementById("fxDetailFrame").contentDocument;d.open();d.write(fix432SampleHtml(x));d.close()}'
    if old_detail in s:
        s=s.replace(old_detail,new_detail)
    if s == old:
        raise SystemExit(f"No changes applied to {p}")
    p.write_text(s,encoding="utf-8")
    print(f"{p}: sample_css={n1}, follow_css={n2}, sha256={hashlib.sha256(s.encode()).hexdigest()}")
