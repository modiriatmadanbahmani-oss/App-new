from pathlib import Path
import hashlib, re
ROOT=Path('.')
APPS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
PATCHES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
PERSIST=[ROOT/'persist.js',ROOT/'WEB_VERSION/persist.js',ROOT/'app/src/main/assets/www/persist.js']
SW=[ROOT/'sw.js',ROOT/'WEB_VERSION/sw.js',ROOT/'app/src/main/assets/www/sw.js']
# Keep the original hidden field for saved records; add one visible, copyable decimal coordinate field.
needle='<input type="hidden" name="GPS محل بارگیری" id="loadgps">'
insert=needle+'<div class="fix469GpsCopyWrap" dir="rtl"><label for="loadGpsCopy">مختصات GPS (قابل کپی برای مسیریابی)</label><div class="fix469GpsCopyRow" dir="ltr"><input id="loadGpsCopy" type="text" readonly inputmode="none" placeholder="35.8465307، 50.8961750" aria-label="GPS coordinates"><button type="button" id="copyLoadGps" onclick="copyLoadGpsCoordinates()">کپی مختصات</button></div><small>ترتیب: عرض جغرافیایی، طول جغرافیایی</small></div>'
for p in APPS:
    s=p.read_text(encoding='utf-8')
    if 'id="loadGpsCopy"' not in s:
        n=s.count(needle)
        if n!=1: raise SystemExit(f'FIX469: expected exactly one hidden GPS field in {p}, found {n}')
        s=s.replace(needle,insert,1)
    # Ensure native callback stores exactly the same decimal pair in hidden and visible controls.
    anchor="const latText=latitude.toFixed(7),lonText=longitude.toFixed(7),a=document.getElementById('loadLat'),b=document.getElementById('loadLon'),c=document.getElementById('loadgps');"
    if anchor not in s: raise SystemExit(f'FIX469: GPS callback anchor missing in {p}')
    repl=anchor+"\n const pair=latText+'، '+lonText,copyField=document.getElementById('loadGpsCopy');if(copyField)copyField.value=pair;"
    s=s.replace(anchor,repl,1)
    s=s.replace("if(c)c.value=latText+', '+lonText;","if(c)c.value=latText+', '+lonText;",1)
    # Persist coordinate copy field when editing an existing loading record.
    old="if(a){a.value=latText;a.setAttribute('dir','ltr');a.style.direction='ltr';}"
    new="if(a){a.value=latText;a.setAttribute('dir','ltr');a.style.direction='ltr';}if(copyField)copyField.value=pair;"
    if old in s:s=s.replace(old,new,1)
    p.write_text(s,encoding='utf-8')
# Remove the previous broken preview click shim and replace it with a real HTML form submission.
preview=r"""
/* FIX469: preview uses the native submit pipeline so selected images are converted before preview. */
(function(){
 const previous=window.loadingPage;
 if(typeof previous!=='function'||previous.__fix469Preview)return;
 const wrapped=function(){
  const result=previous.apply(this,arguments);
  const form=document.getElementById('loadingForm315')||document.getElementById('loadingForm');
  const button=form&&form.querySelector('button.save[type="submit"],button[type="submit"].save');
  if(button&&!button.dataset.fix469Preview){
   button.dataset.fix469Preview='1';
   button.type='button';
   button.addEventListener('click',function(event){
    event.preventDefault();
    if(typeof form.reportValidity==='function'&&!form.reportValidity())return;
    if(typeof form.requestSubmit==='function')form.requestSubmit();
    else {
      const submitEvent=new Event('submit',{bubbles:true,cancelable:true});
      if(form.dispatchEvent(submitEvent)&&typeof form.onsubmit==='function')form.onsubmit.call(form,submitEvent);
    }
   });
  }
  return result;
 };
 wrapped.__fix469Preview=true;
 window.loadingPage=wrapped;
})();
"""
for p in PATCHES:
    t=p.read_text(encoding='utf-8')
    t,n=re.subn(r'/\* FIX468: make the loading preview button invoke the form handler explicitly in Android WebView\. \*/\s*\(function\(\)\{.*?window\.loadingPage=wrapped;\s*\}\)\(\);', '', t, count=1, flags=re.S)
    if n==0 and 'FIX469: preview uses the native submit pipeline' not in t:
        # The old shim may be absent in one mirror, but do not append duplicate wrappers.
        pass
    if 'FIX469: preview uses the native submit pipeline' not in t:t+='\n'+preview+'\n'
    # Add a copy button handler that works in Android WebView even without Clipboard API permission.
    copyjs=r"""
/* FIX469: copy GPS decimal pair in the exact Google Maps/routing order. */
window.copyLoadGpsCoordinates=function(){
 const el=document.getElementById('loadGpsCopy');
 const value=String(el&&el.value||'').trim();
 if(!value){if(typeof appToast==='function')appToast('ابتدا مختصات GPS را دریافت کنید');return;}
 if(navigator.clipboard&&navigator.clipboard.writeText){
  navigator.clipboard.writeText(value).then(()=>{if(typeof appToast==='function')appToast('مختصات کپی شد')}).catch(()=>fallback());
 }else fallback();
 function fallback(){
  try{el.removeAttribute('readonly');el.select();el.setSelectionRange(0,el.value.length);const ok=document.execCommand('copy');el.setAttribute('readonly','readonly');if(typeof appToast==='function')appToast(ok?'مختصات کپی شد':'مختصات را انتخاب و کپی کنید');}
  catch(e){if(typeof appToast==='function')appToast('مختصات را انتخاب و کپی کنید');}
 }
};
"""
    if 'FIX469: copy GPS decimal pair' not in t:t+='\n'+copyjs+'\n'
    css=r"""
/* FIX469: one clear left-to-right, copyable GPS coordinate pair. */
#loadingForm315 .fix469GpsCopyWrap,#loadingForm .fix469GpsCopyWrap{display:block!important;width:100%!important;box-sizing:border-box!important;margin:8px 0!important}
.fix469GpsCopyWrap>label{display:block!important;text-align:right!important;font:13px Tahoma,sans-serif!important;margin:4px 0!important}
.fix469GpsCopyRow{display:flex!important;flex-direction:row!important;gap:7px!important;width:100%!important;align-items:stretch!important}
.fix469GpsCopyRow input{flex:1 1 auto!important;min-width:0!important;width:0!important;direction:ltr!important;unicode-bidi:isolate!important;text-align:center!important;font:16px Arial,sans-serif!important;letter-spacing:.1px!important}
.fix469GpsCopyRow button{flex:0 0 auto!important;white-space:nowrap!important}
.fix469GpsCopyWrap small{display:block!important;text-align:right!important;font:11px Tahoma,sans-serif!important;margin-top:4px!important}
"""
    if 'FIX469: one clear left-to-right' not in t:
        t+='\n(function(){if(document.getElementById("fix469GpsCopyCss"))return;const st=document.createElement("style");st.id="fix469GpsCopyCss";st.textContent='+repr(css)+';document.head.appendChild(st)})();\n'
    p.write_text(t,encoding='utf-8')
# Bump cache/version query keys so Android WebView cannot keep the old broken JS.
for group,label in [(PERSIST,'persist.js'),(SW,'sw.js')]:
    for p in group:
        t=p.read_text(encoding='utf-8')
        if label=='persist.js':
            t=re.sub(r'(patches\.js\?v=)\d+',r'\g<1>469',t)
            t=re.sub(r'(app\.js\?v=)\d+',r'\g<1>469',t)
        else:
            t=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix469-gps-copy-preview';",t,count=1)
            if "mineapp-fix469-gps-copy-preview" not in t: raise SystemExit(f'FIX469 cache key missing in {p}')
        p.write_text(t,encoding='utf-8')
for group,label in [(APPS,'app.js'),(PATCHES,'patches.js'),(PERSIST,'persist.js'),(SW,'sw.js')]:
    hs={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hs)!=1:raise SystemExit(f'FIX469 {label} mirrors differ')
print('FIX469 applied: decimal GPS pair copy field, native form submit preview pipeline for selected photos, synchronized runtime mirrors and cache bump.')
