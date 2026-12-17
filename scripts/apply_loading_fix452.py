from pathlib import Path
import re, hashlib
root=Path('.')
paths=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
for p in paths[:1]:
 s=p.read_text(encoding='utf-8')
 old="const max=800,scale=Math.min(1,max/im.width,max/im.height)"
 old720="const max=(form&&(form.id==='loadingForm315'||form.id==='loadingForm'))?720:800,scale=Math.min(1,max/im.width,max/im.height)"
 new="const max=(form&&(form.id==='loadingForm315'||form.id==='loadingForm'))?600:800,scale=Math.min(1,max/im.width,max/im.height)"
 if old in s:s=s.replace(old,new,1)
 elif old720 in s:s=s.replace(old720,new,1)
 elif new not in s:raise SystemExit(f'FIX452 image resize anchor missing in {p}')
 newq="resolve(c.toDataURL('image/jpeg',(form&&(form.id==='loadingForm315'||form.id==='loadingForm'))?.32:.55))"
 startq=s.find("resolve(c.toDataURL('image/jpeg',")
 if startq>=0:
  endq=s.find("))",startq)+2
  if endq<2:raise SystemExit(f'FIX452 image quality close missing in {p}')
  s=s[:startq]+newq+s[endq:]
 elif newq not in s:raise SystemExit(f'FIX452 image quality anchor missing in {p}')
 # FIX454: patch the ACTUAL active attachment compressor, which FIX318 replaces fileInputsToData with.
 active="async function fix318CompressImage(data){"
 pos=s.find(active)
 if pos<0:raise SystemExit(f'FIX454 active FIX318 compressor missing in {p}')
 end=s.find("  fileInputsToData=async function(form){",pos)
 if end<0:raise SystemExit(f'FIX454 active fileInputsToData wrapper missing in {p}')
 segment=s[pos:end]
 segment=segment.replace("const max=1280,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);","const max=600,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);",1)
 segment=segment.replace("let result=c.toDataURL('image/jpeg',0.72);","let result=c.toDataURL('image/jpeg',0.38);",1)
 if "const max=600" not in segment or "toDataURL('image/jpeg',0.38)" not in segment:raise SystemExit(f'FIX454 compressor edits failed in {p}')
 s=s[:pos]+segment+s[end:]
 # FIX454: patch the ACTUAL active attachment compressor, which FIX318 replaces fileInputsToData with.
 active="async function fix318CompressImage(data){"
 pos=s.find(active)
 if pos<0:raise SystemExit(f'FIX454 active FIX318 compressor missing in {p}')
 end=s.find("  fileInputsToData=async function(form){",pos)
 if end<0:raise SystemExit(f'FIX454 active fileInputsToData wrapper missing in {p}')
 segment=s[pos:end]
 segment=segment.replace("const max=1280,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);","const max=600,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);",1)
 segment=segment.replace("let result=c.toDataURL('image/jpeg',0.72);","let result=c.toDataURL('image/jpeg',0.38);",1)
 if "const max=600" not in segment or "toDataURL('image/jpeg',0.38)" not in segment:raise SystemExit(f'FIX454 compressor edits failed in {p}')
 s=s[:pos]+segment+s[end:]
 # Bump WebView/service-worker cache keys so the installed app cannot keep serving the previous 447 JS bundle.
 p.write_text(s,encoding='utf-8')
for mirror in paths[1:]:mirror.write_text(paths[0].read_text(encoding='utf-8'),encoding='utf-8')
# FIX454: bust persisted WebView service worker caches in every bundled web root.
for webroot in [root,root/'WEB_VERSION',root/'app/src/main/assets/www']:
 for name in ['index.html','persist.js','sw.js']:
  q=webroot/name
  if q.exists():
   t=q.read_text(encoding='utf-8').replace('v=447','v=454').replace('v=447','v=454')
   t=t.replace('mineapp-v44-fix447-a4-driver-report','mineapp-v45-fix454-loading-photo')
   q.write_text(t,encoding='utf-8')
patches=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
patch=patches[0]
s=patch.read_text(encoding='utf-8')
marker='/* FIX452/FIX454: active FIX318 photo compressor and real delete/reselect handler. */'
block=r"""
/* FIX452/FIX454: active FIX318 image compressor, actual photo delete/reselect handler, and service-worker cache bust. */
(function fix452LoadingPhotoReselect(){
 if(window.__fix452LoadingPhoto)return;window.__fix452LoadingPhoto=true;
 const bind=()=>{
  const f=document.getElementById('loadingForm315')||document.getElementById('loadingForm');if(!f)return;
  f.querySelectorAll('input[type=file]').forEach(input=>{
   const row=input.closest('.loadingPhotoRow,[data-loading-photo]');if(!row||input.dataset.fix452)return;input.dataset.fix452='1';
   const status=row.querySelector('[data-loading-preview],.loadingPhotoStatus');
   const del=row.querySelector('.loadingPhotoDelete');
   if(del&&!del.dataset.fix454Delete){
    del.dataset.fix454Delete='1';
    del.onclick=()=>{
     input.value='';row.dataset.remove='1';row.dataset.photoRemoved='1';
     if(status){status.textContent='عکس قبلی حذف شد؛ انتخاب مجدد را انجام دهید.';status.style.display='block';}
     del.disabled=false;del.textContent='حذف / انتخاب مجدد';
     input.disabled=false;input.style.display='block';input.removeAttribute('hidden');
     try{input.click();}catch(e){}
    };
   }

   const del=row.querySelector('.loadingPhotoDelete');
   if(del&&!del.dataset.fix454Delete){
    del.dataset.fix454Delete='1';
    del.onclick=()=>{
     input.value='';row.dataset.remove='1';row.dataset.photoRemoved='1';
     if(status){status.textContent='عکس قبلی حذف شد؛ انتخاب مجدد را انجام دهید.';status.style.display='block';}
     del.disabled=false;del.textContent='حذف / انتخاب مجدد';
     input.disabled=false;input.style.display='block';input.removeAttribute('hidden');
     try{input.click();}catch(e){}
    };
   }

   input.addEventListener('change',()=>{
    if(!input.files||!input.files[0])return;
    row.dataset.remove='0';row.dataset.photoRemoved='0';
    const b=row.querySelector('.loadingPhotoDelete');if(b){b.disabled=false;b.textContent='حذف';}
    if(status){status.textContent='عکس جدید انتخاب شد: '+input.files[0].name;status.style.display='block';}
   });
  });
 };
 const root=document.getElementById('view');
 if(root&&window.MutationObserver)new MutationObserver(bind).observe(root,{childList:true,subtree:true});
 bind();
 const old=window.clearLoadingPhoto;
 window.clearLoadingPhoto=function(button){
  const row=button&&button.closest('.loadingPhotoRow,[data-loading-photo]');if(!row)return;
  const input=row.querySelector('input[type=file]'),status=row.querySelector('[data-loading-preview],.loadingPhotoStatus');
  if(input)input.value='';
  row.dataset.remove='1';row.dataset.photoRemoved='1';
  if(status){status.textContent='عکس قبلی حذف شد؛ همین‌جا روی «انتخاب فایل» بزنید و عکس جدید را انتخاب کنید.';status.style.display='block';}if(input){input.disabled=false;input.style.display='block';input.removeAttribute('hidden');}
  if(button){button.disabled=false;button.textContent='حذف عکس';}
  if(typeof appToast==='function')appToast('عکس از فرم حذف شد؛ می‌توانید عکس دیگری انتخاب کنید');
  if(typeof old==='function'&&button===undefined)old(button);
 };
 window.fix452ResetLoadingPhoto=function(input){
  const row=input&&input.closest('.loadingPhotoRow,[data-loading-photo]');if(!row)return;
  row.dataset.remove='0';row.dataset.photoRemoved='0';
 };
})();
"""
if marker in s:
 start=s.index(marker);end=s.index('})();',start)+4;s=s[:start]+block.strip()+s[end:]
 if marker not in s or 'همین‌جا روی «انتخاب فایل»' not in s:raise SystemExit('FIX452 photo handler replacement failed')
else:s+=block
patch.write_text(s,encoding='utf-8')
for mirror in patches[1:]:mirror.write_text(s,encoding='utf-8')
app_hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
patch_hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in patches]
if len(set(app_hashes))!=1 or len(set(patch_hashes))!=1:raise SystemExit('FIX452 runtime mirrors are not synchronized')
print('FIX452: loading image dimensions/quality reduced; deleting photos leaves file input available for immediate reselection.')
