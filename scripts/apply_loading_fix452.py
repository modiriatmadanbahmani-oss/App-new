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
 p.write_text(s,encoding='utf-8')
for mirror in paths[1:]:mirror.write_text(paths[0].read_text(encoding='utf-8'),encoding='utf-8')
patches=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
patch=patches[0]
s=patch.read_text(encoding='utf-8')
marker='/* FIX452: loading photo reselect/reset and compact image storage. */'
block=r"""
/* FIX452: loading photo reselect/reset and compact image storage. */
(function fix452LoadingPhotoReselect(){
 if(window.__fix452LoadingPhoto)return;window.__fix452LoadingPhoto=true;
 const bind=()=>{
  const f=document.getElementById('loadingForm315')||document.getElementById('loadingForm');if(!f)return;
  f.querySelectorAll('input[type=file]').forEach(input=>{
   const row=input.closest('.loadingPhotoRow,[data-loading-photo]');if(!row||input.dataset.fix452)return;input.dataset.fix452='1';
   const status=row.querySelector('[data-loading-preview],.loadingPhotoStatus');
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
