from pathlib import Path
import hashlib

ROOT=Path(".")
asset=ROOT/"app/src/main/assets/www/patches.js"
if not asset.is_file(): raise SystemExit("FIX522: patches.js missing")
s=asset.read_text(encoding="utf-8")
patch=r"""
/* FIX522: restore working edit action and remove clipped daily-total box and green sticky bar. */
(function fix522DriverWorkDetail(){
 if(window.__FIX522__)return;window.__FIX522__=true;
 const view=()=>document.getElementById('view');
 const clean=v=>String(v??'').replace(/\\s+/g,' ').trim();
 let activeIndex=-1;
 const prior=window.driverWorkDetail;
 if(typeof prior==='function'&&!prior.__fix522){
  const wrapped=function(index){
   activeIndex=Number(index);
   const result=prior.apply(this,arguments);
   setTimeout(decorate,0);
   return result;
  };
  wrapped.__fix522=true;window.driverWorkDetail=wrapped;
 }
 function decorate(){
  const root=view(),page=root?.querySelector('.page');if(!page)return;
  const del=[...page.querySelectorAll('button')].find(b=>/حذف این ثبت/.test(clean(b.textContent)));
  if(!del)return;
  page.id='driverWorkDetailPage';
  page.classList.add('fix522DriverWorkDetail');
  page.querySelectorAll('.fix378-backbar').forEach(x=>x.remove());
  page.querySelectorAll('.fix519DetailActions').forEach(x=>x.remove());
  const oldEdit=[...page.querySelectorAll('button')].find(b=>/ویرایش ثبت/.test(clean(b.textContent)));
  if(oldEdit)oldEdit.remove();
  const row=document.createElement('div');row.className='fix522DetailActions';
  const edit=document.createElement('button');edit.type='button';edit.textContent='ویرایش ثبت';
  edit.addEventListener('click',()=>{
   const index=Number.isInteger(activeIndex)&&activeIndex>=0?activeIndex:Number(edit.dataset.recordIndex);
   if(typeof window.driverWorkEdit==='function')window.driverWorkEdit(index);
   else if(typeof driverWorkEdit==='function')driverWorkEdit(index);
   else if(typeof window.appToast==='function')window.appToast('فرم ویرایش در دسترس نیست؛ لطفاً دوباره وارد جزئیات شوید.');
  });
  edit.dataset.recordIndex=String(activeIndex);
  row.appendChild(edit);
  del.parentNode.insertBefore(row,del);row.appendChild(del);
  const total=page.querySelector('.fix378-daily-total');
  if(total){
   total.style.cssText='box-sizing:border-box!important;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px 12px;width:100%;min-height:104px;height:auto;overflow:visible;margin:18px 0 20px;padding:22px 14px;border:2px solid #147d50;border-radius:18px;background:#eef8f1;font-size:clamp(17px,4.5vw,22px);font-weight:700;line-height:1.65;text-align:center;direction:rtl;white-space:normal';
   total.querySelectorAll('span').forEach(x=>{x.style.cssText='display:inline-block;max-width:100%;overflow-wrap:anywhere;line-height:1.65'});
  }
 }
 const css=document.createElement('style');
 css.textContent='#view .fix522DriverWorkDetail .fix378-backbar{display:none!important}#view .fix522DetailActions{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:10px!important;width:100%!important;margin:14px 0!important;align-items:stretch!important}#view .fix522DetailActions>button{box-sizing:border-box!important;flex:1 1 0!important;min-width:0!important;width:50%!important;margin:0!important;white-space:normal!important}#view .fix522DriverWorkDetail .fix378-daily-total{box-sizing:border-box!important;min-height:104px!important;height:auto!important;overflow:visible!important;padding:22px 14px!important;line-height:1.65!important;margin-bottom:20px!important}#view .fix522DriverWorkDetail{padding-bottom:18px!important;border:0!important;box-shadow:none!important}';
 document.head.appendChild(css);
 const root=view();if(root&&!root.dataset.fix522Observer){root.dataset.fix522Observer='1';new MutationObserver(()=>{const p=root.querySelector('.page');if(p?.querySelector('button')&&[...p.querySelectorAll('button')].some(b=>/حذف این ثبت/.test(clean(b.textContent))))decorate()}).observe(root,{childList:true,subtree:true});}
 setTimeout(decorate,0);
})();
"""
if "FIX522: restore working edit action" not in s:s+="\n"+patch+"\n"
asset.write_text(s,encoding="utf-8")
for p in (ROOT/"patches.js",ROOT/"WEB_VERSION"/"patches.js"):
 p.write_bytes(asset.read_bytes())
for n in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
 paths=(ROOT/n,ROOT/"WEB_VERSION"/n,ROOT/"app/src/main/assets/www"/n)
 if any(not x.is_file() for x in paths) or len({hashlib.sha256(x.read_bytes()).hexdigest() for x in paths})!=1:
  raise SystemExit("FIX522 runtime mirror mismatch: "+n)
if "fix522DetailActions" not in s or "fix378-backbar" not in s:raise SystemExit("FIX522 audit failed")
print("FIX522 OK: working edit action beside delete, daily total box fully visible, green sticky bar removed; mirrors identical.")
