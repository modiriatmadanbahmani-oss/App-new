#!/usr/bin/env python3
from pathlib import Path
import re, hashlib
root=Path(".")
app=root/"app/src/main/assets/www/app.js"
if not app.is_file(): raise SystemExit("FIX495 app.js missing")
s=app.read_text(encoding="utf-8")
anchor="  function showPreview(data,onSave,record){"
if anchor not in s: raise SystemExit("FIX495 active loading preview insertion point missing")
patch=r"""
  // FIX495: export the exact visible FIX372 A4 preview DOM, not a separately redrawn approximation.
  window.makeLoadingPreviewImage = async function(record){
    const overlay=document.getElementById('loadingA4Confirm');
    const sheet=overlay&&overlay.querySelector('.lp-sheet');
    if(!overlay||!sheet)throw new Error('صفحه پیش‌نمایش فعلی برای عکسبرداری پیدا نشد');
    if(document.fonts&&document.fonts.ready)try{await document.fonts.ready}catch(_){}
    const images=Array.from(sheet.querySelectorAll('img'));
    await Promise.all(images.map(im=>im.complete?Promise.resolve():new Promise(resolve=>{
      const timer=setTimeout(resolve,8000);im.addEventListener('load',()=>{clearTimeout(timer);resolve()},{once:true});
      im.addEventListener('error',()=>{clearTimeout(timer);resolve()},{once:true});
    })));
    const rect=sheet.getBoundingClientRect();
    const width=Math.max(1,Math.round(rect.width)),height=Math.max(1,Math.round(rect.height));
    const scale=Math.min(3,Math.max(2,Math.floor(3600/Math.max(width,height))));
    const clone=sheet.cloneNode(true);
    clone.style.setProperty('width',width+'px','important');
    clone.style.setProperty('height',height+'px','important');
    clone.style.setProperty('min-height',height+'px','important');
    clone.style.setProperty('max-height',height+'px','important');
    clone.style.setProperty('margin','0','important');
    clone.style.setProperty('overflow','hidden','important');
    clone.querySelectorAll('img').forEach(im=>{im.loading='eager';im.decoding='sync'});
    const style=Array.from(overlay.querySelectorAll('style')).map(x=>x.textContent).join('\n');
    const markup='<div xmlns="http://www.w3.org/1999/xhtml" id="loadingA4Confirm" style="position:relative!important;display:block!important;inset:auto!important;width:'+width+'px!important;height:'+height+'px!important;min-height:'+height+'px!important;overflow:hidden!important;background:#fff!important;direction:rtl!important;font-family:Tahoma,Arial,sans-serif!important"><style>'+style+'</style>'+clone.outerHTML+'</div>';
    const svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xhtml="http://www.w3.org/1999/xhtml" width="'+(width*scale)+'" height="'+(height*scale)+'" viewBox="0 0 '+width+' '+height+'"><foreignObject x="0" y="0" width="'+width+'" height="'+height+'">'+markup+'</foreignObject></svg>';
    const uri='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
    const image=new Image();
    await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=()=>reject(new Error('تبدیل پیش‌نمایش فعلی به تصویر ناموفق بود'));image.src=uri});
    const canvas=document.createElement('canvas');canvas.width=width*scale;canvas.height=height*scale;
    const ctx=canvas.getContext('2d');if(!ctx)throw new Error('ساخت تصویر JPG در گوشی پشتیبانی نمی‌شود');
    ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.drawImage(image,0,0,canvas.width,canvas.height);
    const data=canvas.toDataURL('image/jpeg',.94);
    if(!data||data.length<1000)throw new Error('تصویر پیش‌نمایش خالی تولید شد');
    return data;
  };
"""
if "FIX495: export the exact visible FIX372 A4 preview DOM" not in s:
 s=s.replace(anchor,patch+"\n"+anchor,1)
# FIX495 correction: keep the visible overlay alive until its exact sheet is rasterized.
s=s.replace("      overlay.remove();\\n      appToast('اطلاعات بارگیری با موفقیت در برنامه ثبت شد');","      appToast('اطلاعات بارگیری با موفقیت در برنامه ثبت شد');",1)
s=s.replace("      if(typeof window.openNewLoadingForm337==='function')window.openNewLoadingForm337();","      overlay.remove();\\n      if(typeof window.openNewLoadingForm337==='function')window.openNewLoadingForm337();",1)
if "overlay.querySelector('.lp-sheet')" not in s: raise SystemExit("FIX495 exact .lp-sheet selector not applied")
if "overlay.remove();\\n      if(typeof window.openNewLoadingForm337" not in s: raise SystemExit("FIX495 overlay close relocation not applied")
app.write_text(s,encoding="utf-8")
# Sync packaged and web copies from the authoritative runtime.
for p in [root/"app.js",root/"WEB_VERSION/app.js",root/"app/src/main/assets/www/app.js"]:
 if not p.is_file(): raise SystemExit("FIX495 app.js mirror missing: "+str(p))
 p.write_bytes(app.read_bytes())
for p in [root/"persist.js",root/"WEB_VERSION/persist.js",root/"app/src/main/assets/www/persist.js"]:
 if not p.is_file(): raise SystemExit("FIX495 persist.js mirror missing: "+str(p))
 t=p.read_text(encoding="utf-8")
 t=re.sub(r"(app\.js\?v=)\d+",r"\g<1>495",t)
 t=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>495",t)
 p.write_text(t,encoding="utf-8")
for name in ["app.js","persist.js"]:
 ps=[root/name,root/"WEB_VERSION"/name,root/"app/src/main/assets/www"/name]
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in ps})!=1: raise SystemExit("FIX495 runtime mirror mismatch: "+name)
print("FIX495 applied: JPG export now snapshots the exact active loading preview DOM at high resolution.")
