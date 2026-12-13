#!/usr/bin/env python3
from pathlib import Path
import re, hashlib

roots = [Path("app.js"), Path("WEB_VERSION/app.js"), Path("app/src/main/assets/www/app.js")]
sample_css = """<style>
@page{size:A4;margin:6mm}
*{box-sizing:border-box}
html,body{margin:0;padding:0;width:100%}
body{font:7.5pt/1.2 Tahoma,Arial;direction:rtl;color:#17231e}
.sheet{border:1px solid #87978f;padding:3mm;min-height:0;width:100%;margin:0 auto}
.brand{text-align:center;font-size:11pt;font-weight:bold;border-bottom:1.5px solid #315344;padding:3px;margin-bottom:4px}
.title{text-align:center;font-size:9.5pt;font-weight:bold;margin:4px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px 4px}
.f{border:1px solid #aab8b0;padding:3px;min-height:18px;overflow-wrap:anywhere;break-inside:avoid;font-size:7pt}
.f b{display:block;color:#385448;font-size:6.5pt}
.full{grid-column:1/-1}
.photos{display:grid;grid-template-columns:1fr 1fr;gap:5px;margin-top:5px;break-inside:avoid;page-break-inside:avoid}
.photo{text-align:center;border:1px solid #87978f;padding:3px;break-inside:avoid}
.photo img,.empty{width:100%;height:25mm;object-fit:contain}
.empty{display:grid;place-items:center;color:#888}
.sign{text-align:left;margin-top:5px;border-top:1px solid #aaa;padding-top:3px;font-size:7pt}
@media screen{body{max-width:none;margin:0;padding:8px;background:#eee}.sheet{width:100%;max-width:210mm;background:white;box-shadow:0 2px 10px #aaa;margin:0 auto}}
@media screen and (max-width:700px){.grid{grid-template-columns:1fr 1fr}.photos{grid-template-columns:1fr 1fr}.photo img,.empty{height:25mm}.sheet{padding:8px}.brand{font-size:10pt}}
@media print{html,body{width:100%;margin:0;padding:0;background:#fff}.sheet{width:100%;max-width:none;border:0;padding:0;box-shadow:none}.grid{grid-template-columns:repeat(3,minmax(0,1fr))}.photos{grid-template-columns:1fr 1fr}.photo img,.empty{height:25mm}.f,.photo{break-inside:avoid;page-break-inside:avoid}}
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
preview_fn = """function fix432PreviewSample(x){let old=document.getElementById('fxSamplePreview');if(old)old.remove();view.innerHTML='<div class="page" id="fxSamplePreview"><h3>پیش‌نمایش برگه A4 — '+esc(x['کد نمونه'])+'</h3><p class="notice">پیش از تأیید، مشخصات و عکس‌ها را کنترل کنید. هنوز ذخیره نشده است.</p><iframe id="fxSamplePreviewFrame" title="پیش‌نمایش A4 نمونه" scrolling="no" style="display:block;width:100%;height:300px;min-height:0;border:1px solid #aaa;background:white;overflow:hidden"></iframe><div class="list fxSampleActions"><button class="save" onclick="fix432SaveSample()">تأیید و ذخیره نهایی</button><button onclick="fix432Print(fix432SampleHtml(window._fxSamplePending))">چاپ / ذخیره PDF</button><button onclick="fix432Form()">بازگشت به فرم</button></div></div>';let frame=document.getElementById('fxSamplePreviewFrame'),d=frame.contentDocument;d.open();d.write(fix432SampleHtml(x));d.close();let resize=()=>{let h=Math.max(d.documentElement.scrollHeight,d.body.scrollHeight);frame.style.height=(h+12)+'px'};resize();setTimeout(resize,150);setTimeout(resize,500);document.getElementById('fxSamplePreview').scrollTop=0;}"""
detail_fn = """function fix432Detail(code){let x=fix432S().find(y=>y['کد نمونه']===decodeURIComponent(code));if(!x)return samplePage();window._fxSamplePending=x;view.innerHTML='<div class="page" id="fxSampleDetail"><button class="back" onclick="samplePage()">بازگشت</button><h2>پیش‌نمایش نمونه '+esc(x['کد نمونه'])+'</h2><iframe id="fxDetailFrame" title="فرم نمونه A4" scrolling="no" style="display:block;width:100%;height:300px;min-height:0;border:1px solid #aaa;overflow:hidden"></iframe><button class="save" onclick="fix432Print(fix432SampleHtml(window._fxSamplePending))">چاپ / PDF</button></div>';let frame=document.getElementById('fxDetailFrame'),d=frame.contentDocument;d.open();d.write(fix432SampleHtml(x));d.close();let resize=()=>{frame.style.height=(Math.max(d.documentElement.scrollHeight,d.body.scrollHeight)+12)+'px'};resize();setTimeout(resize,150);setTimeout(resize,500)}"""

for p in roots:
    if not p.exists():
        raise SystemExit(f"Missing source mirror: {p}")
    s = p.read_text(encoding="utf-8")
    old = s
    s, n1 = re.subn(r"(function fix432SampleHtml\(x\)\{.*?)(<style>.*?</style>)",
                    lambda m: m.group(1)+sample_css, s, count=1, flags=re.S)
    if n1 != 1:
        raise SystemExit(f"Could not locate sample A4 stylesheet in {p}")
    s, n2 = re.subn(r"(function fix432FollowHtml\(x,s\)\{.*?)(<style>.*?</style>)",
                    lambda m: m.group(1)+follow_css, s, count=1, flags=re.S)
    if n2 != 1:
        raise SystemExit(f"Could not locate follow-up A4 stylesheet in {p}")
    s, n3 = re.subn(r"function fix432PreviewSample\(x\)\{.*?\}(?=function fix432SaveSample)",
                    lambda m: preview_fn, s, count=1, flags=re.S)
    if n3 != 1:
        raise SystemExit(f"Could not locate sample preview flow in {p}")
    s, n4 = re.subn(r"function fix432Detail\(code\)\{.*?\}(?=function fix432Follow)",
                    lambda m: detail_fn, s, count=1, flags=re.S)
    if n4 != 1:
        raise SystemExit(f"Could not locate saved sample detail preview in {p}")
    if s == old:
        raise SystemExit(f"No changes applied to {p}")
    p.write_text(s, encoding="utf-8")
    print(f"{p}: sample_css={n1}, follow_css={n2}, preview_flow={n3}, detail_flow={n4}, sha256={hashlib.sha256(s.encode()).hexdigest()}")
