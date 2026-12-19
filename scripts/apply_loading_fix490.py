#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(".")
MIRRORS = [ROOT / "app.js", ROOT / "WEB_VERSION/app.js", ROOT / "app/src/main/assets/www/app.js"]
PATCHES = [ROOT / "patches.js", ROOT / "WEB_VERSION/patches.js", ROOT / "app/src/main/assets/www/patches.js"]
PERSIST = [ROOT / "persist.js", ROOT / "WEB_VERSION/persist.js", ROOT / "app/src/main/assets/www/persist.js"]

old_marker = "/* FIX468: make the loading preview button invoke the form handler explicitly in Android WebView. */"
new_tail = r'''/* FIX490: preserve the real submit event so the active FIX372 preview pipeline receives it.
   FIX468 changed the submit button to type=button and called form.onsubmit directly.
   That bypassed FIX372's capturing submit listener, so FIX481/FIX483/FIX488 never ran. */
(function fix490RestoreLoadingSubmit(){
  const previous = window.loadingPage;
  if (typeof previous !== 'function' || previous.__fix490SubmitRouting) return;
  const wrapped = function(){
    const result = previous.apply(this, arguments);
    const form = document.getElementById('loadingForm315');
    const button = form && form.querySelector('button.save');
    if (button) {
      button.type = 'submit';
      button.dataset.fix490SubmitRouting = '1';
    }
    return result;
  };
  wrapped.__fix490SubmitRouting = true;
  window.loadingPage = wrapped;
})();
'''
for path in MIRRORS:
    if not path.is_file():
        raise SystemExit("Missing app.js mirror: " + str(path))
    data = path.read_text(encoding="utf-8")
    if old_marker in data:
        data = data[:data.index(old_marker)] + new_tail
    elif "fix490RestoreLoadingSubmit" not in data:
        raise SystemExit("FIX468 active handler marker not found in " + str(path))
    path.write_text(data, encoding="utf-8")

anchor = "    toolbar.insertBefore(jpg,finalButton||null);"
addition = r'''    toolbar.insertBefore(jpg,finalButton||null);

    /* FIX490_PREVIEW_PDF_BUTTON: print the same active preview as A4 PDF. */
    if(!toolbar.querySelector('.lp-print-pdf')){
      const pdf=document.createElement('button');
      pdf.type='button';pdf.className='lp-print-pdf';
      pdf.textContent='چاپ / ذخیره PDF';
      pdf.style.cssText='background:#174d78;color:#fff;border:0;border-radius:9px;padding:10px 13px;margin:4px;font:bold 13px Tahoma;cursor:pointer;min-height:42px';
      toolbar.insertBefore(pdf,jpg);
      pdf.addEventListener('click',()=>{
        const sheet=o.querySelector('.f372-sheet');
        if(!sheet){notify('صفحه پیش‌نمایش برای چاپ پیدا نشد');return;}
        const baseStyle=o.querySelector('style')?.textContent||'';
        const override='@page{size:A4 portrait;margin:0}html,body{margin:0!important;padding:0!important;width:210mm!important;height:297mm!important;background:#fff!important}#loadingA4Confirm{position:static!important;inset:auto!important;width:210mm!important;height:297mm!important;min-height:0!important;display:block!important;overflow:visible!important;background:#fff!important}#loadingA4Confirm .f372-sheet{width:210mm!important;height:297mm!important;min-height:297mm!important;max-height:297mm!important;margin:0!important;overflow:hidden!important;box-shadow:none!important}';
        const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>گزارش ثبت بارگیری و حمل</title><style>'+baseStyle+override+'</style></head><body><section id="loadingA4Confirm">'+sheet.outerHTML+'</section></body></html>';
        try{
          if(window.MinePrint&&typeof window.MinePrint.printHtml==='function')window.MinePrint.printHtml(html);
          else notify('چاپ PDF در این نسخه در دسترس نیست');
        }catch(e){console.error('FIX490 loading preview PDF failed',e);notify('آماده‌سازی PDF ناموفق بود: '+(e&&e.message?e.message:''));}
      });
    }'''
for path in PATCHES:
    if not path.is_file():
        raise SystemExit("Missing patches.js mirror: " + str(path))
    data = path.read_text(encoding="utf-8")
    if "FIX490_PREVIEW_PDF_BUTTON" not in data:
        if data.count(anchor) != 1:
            raise SystemExit("Expected one FIX372 JPG insertion anchor in " + str(path))
        data = data.replace(anchor, addition, 1)
    path.write_text(data, encoding="utf-8")

for path in PERSIST:
    if not path.is_file():
        raise SystemExit("Missing persist.js mirror: " + str(path))
    data = path.read_text(encoding="utf-8")
    data = data.replace("app.js?v=483", "app.js?v=490")
    data = data.replace("patches.js?v=483", "patches.js?v=490")
    if "app.js?v=490" not in data or "patches.js?v=490" not in data:
        raise SystemExit("Could not bump runtime cache version in " + str(path))
    path.write_text(data, encoding="utf-8")

print("FIX490 applied: active submit event restored, preview JPG/PDF actions reachable, cache version bumped.")
