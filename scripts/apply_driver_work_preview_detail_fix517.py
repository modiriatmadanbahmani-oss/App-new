from pathlib import Path
import hashlib

ROOT=Path(".")
java=ROOT/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file(): raise SystemExit("FIX517: MainActivity.java missing")
j=java.read_text(encoding="utf-8")
a=j.find("    @JavascriptInterface public void captureElementJpg(")
b=j.find("\n    @JavascriptInterface public void saveJpg(",a)
if a<0 or b<0: raise SystemExit("FIX517: native preview JPG bridge not found")
block=j[a:b]
old="float scale=target.getScale();"
new="float scale=activity.getResources().getDisplayMetrics().density*target.getScale();"
if old in block:
    block=block.replace(old,new,1)
elif new not in block:
    raise SystemExit("FIX517: unexpected native capture scale; refusing unsafe replacement")
j=j[:a]+block+j[b:]
java.write_text(j,encoding="utf-8")

patch=r"""
/* FIX517: correct WebView physical-pixel scaling, Persian hourly amount, and driver-detail navigation. */
(function fix517DriverWorkPreviewAndDetails(){
 if(window.__FIX517_DRIVER_WORK__)return;
 window.__FIX517_DRIVER_WORK__=true;
 const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=s=>String(s??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const view=()=>document.getElementById('view');
 // FIX514 passed CSS pixels to a native WebView bitmap. Native capture now multiplies by
 // display density * WebView scale; keep the JS side in document-space CSS coordinates.
 function repairCaptureCall(root){
  if(!root)return;
  const scripts=[...document.scripts].filter(x=>x.textContent&&x.textContent.includes('captureElementJpg'));
  scripts.forEach(x=>{
   x.textContent=x.textContent.replace(/captureElementJpg\(rect\.left,rect\.top,rect\.width,rect\.height,filename,requestId\)/g,
    'captureElementJpg(rect.left+window.scrollX,rect.top+window.scrollY,rect.width,rect.height,filename,requestId)');
  });
 }
 // Normalize the actual hourly-agreement amount input and its displayed value, even if it is
 // dynamically inserted after the driver form is opened.
 function formatAmount(el){
  const label=el.closest('label')?.innerText||el.parentElement?.innerText||'';
  const id=(el.id||'')+' '+(el.name||'')+' '+(el.getAttribute('aria-label')||'');
  if(!/مبلغ.*(توافقی|ساعت)|توافقی.*ساعت/.test(label+' '+id))return;
  if(el.dataset.fix517Amount)return;
  el.dataset.fix517Amount='1';
  if(el.tagName==='INPUT'){
   if(el.type==='number')el.type='text';
   el.inputMode='numeric';el.dir='rtl';el.lang='fa';
   el.value=fa(el.value);
   el.addEventListener('input',()=>{
    const start=el.selectionStart,end=el.selectionEnd;
    let v=fa(el.value).replace(/[^\d۰-۹٬,]/g,'');
    const digits=en(v).replace(/[^\d]/g,'');
    if(digits)v=fa(Number(digits).toLocaleString('en-US')).replace(/,/g,'٬');
    el.value=v;
    try{el.setSelectionRange(el.value.length,el.value.length)}catch(_){}
   });
  }else{el.textContent=fa(el.textContent)}
 }
 function apply(root){
  if(!root)return;
  root.querySelectorAll('input,textarea,output,span,div').forEach(formatAmount);
  // Remove only the two unwanted controls from driver record-detail screens.
  root.querySelectorAll('button,a,[role=button]').forEach(el=>{
   const t=(el.innerText||el.textContent||'').replace(/\s+/g,' ').trim();
   if(/^(ویرایش این ثبت|ویرایش ثبت)$/.test(t))el.remove();
   if(/^(برگشت به کارکرد راننده.?ها|بازگشت به کارکرد راننده.?ها)$/.test(t))el.remove();
  });
 }
 let previous=null,previousScroll=0,detailDepth=0;
 function savePrevious(){
  const root=view();if(!root)return;
  previous=root.innerHTML;previousScroll=window.scrollY||0;detailDepth++;
  try{history.pushState({fix517DriverDetail:detailDepth},'','#driver-detail-'+detailDepth)}catch(_){}
 }
 function restorePrevious(){
  const root=view();if(!root||!previous)return false;
  root.innerHTML=previous;window.scrollTo(0,previousScroll);previous=null;
  apply(root);return true;
 }
 window.fix517ReturnToPreviousDriverPage=restorePrevious;
 window.addEventListener('popstate',()=>{
  if(previous)restorePrevious();
 });
 document.addEventListener('click',e=>{
  const el=e.target?.closest?.('button,a,[role=button]');
  if(!el)return;
  const t=(el.innerText||el.textContent||'').replace(/\s+/g,' ').trim();
  if(el.matches('.fix512OpenFolder')||/^(جزئیات|مشاهده جزئیات|نمایش جزئیات)$/.test(t)){
   if(!previous)savePrevious();
   setTimeout(()=>apply(view()),0);
  }
  if(/^(برگشت به کارکرد راننده.?ها|بازگشت به کارکرد راننده.?ها)$/.test(t)){
   e.preventDefault();e.stopImmediatePropagation();restorePrevious();
  }
 },true);
 const root=view();
 if(root&&!root.dataset.fix517Observer){
  root.dataset.fix517Observer='1';
  new MutationObserver(()=>apply(root)).observe(root,{childList:true,subtree:true,characterData:true});
 }
 apply(root);
})();
"""
for p in [ROOT/"patches.js",ROOT/"WEB_VERSION/patches.js",ROOT/"app/src/main/assets/www/patches.js"]:
    if not p.is_file(): raise SystemExit(f"FIX517 runtime missing: {p}")
    s=p.read_text(encoding="utf-8")
    if "FIX517: correct WebView physical-pixel scaling" not in s:s += "\n"+patch+"\n"
    p.write_text(s,encoding="utf-8")

# Bump cache references so Android loads the corrected runtime.
for p in [ROOT/"persist.js",ROOT/"WEB_VERSION/persist.js",ROOT/"app/src/main/assets/www/persist.js"]:
    if p.is_file():
        s=p.read_text(encoding="utf-8")
        import re
        s=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>517",s)
        p.write_text(s,encoding="utf-8")

for name in ["app.js","patches.js","persist.js"]:
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,ROOT/"app/src/main/assets/www"/name]
    if all(p.is_file() for p in copies) and len({hashlib.sha256(p.read_bytes()).hexdigest() for p in copies})!=1:
        raise SystemExit("FIX517 runtime mirrors differ: "+name)
print("FIX517 applied: native capture uses density-aware physical pixels; hourly amount uses Persian digits; driver details remove redundant controls and preserve previous page for Back.")
