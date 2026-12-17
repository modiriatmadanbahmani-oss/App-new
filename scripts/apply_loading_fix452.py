from pathlib import Path
import hashlib
root=Path('.')
app_paths=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
base=app_paths[0]
s=base.read_text(encoding='utf-8')
# FIX454: repair legacy malformed expression persisted by the previous broken patch's repeated suffix.
bad="resolve(c.toDataURL('image/jpeg',(form&&(form.id==='loadingForm315'||form.id==='loadingForm'))?.32:.55))?.32:.55))"
good="resolve(c.toDataURL('image/jpeg',(form&&(form.id==='loadingForm315'||form.id==='loadingForm'))?.32:.55))"
if bad in s:s=s.replace(bad,good)

# FIX318 is the active attachment converter; patching the earlier fileInputsToData declaration alone is ineffective.
start=s.find("async function fix318CompressImage(data){")
if start<0: raise SystemExit("FIX454: active fix318CompressImage function missing")
end=s.find("  fileInputsToData=async function(form){",start)
if end<0: raise SystemExit("FIX454: active FIX318 fileInputsToData wrapper missing")
seg=s[start:end]
old="const max=1280,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);"
new="const max=600,scale=Math.min(1,max/im.naturalWidth,max/im.naturalHeight);"
if old in seg: seg=seg.replace(old,new,1)
elif new not in seg: raise SystemExit("FIX454: image dimension setting not recognized")
oldq="let result=c.toDataURL('image/jpeg',0.72);"
newq="let result=c.toDataURL('image/jpeg',0.38);"
if oldq in seg: seg=seg.replace(oldq,newq,1)
elif newq not in seg: raise SystemExit("FIX454: active JPEG quality setting not recognized")
s=s[:start]+seg+s[end:]
base.write_text(s,encoding='utf-8')
for p in app_paths[1:]: p.write_text(s,encoding='utf-8')
# Invalidate the persisted service worker and bundle URLs so WebView doesn't continue loading cached v447 JS.
for webroot in [root,root/'WEB_VERSION',root/'app/src/main/assets/www']:
 for name in ['index.html','persist.js','sw.js']:
  p=webroot/name
  if p.exists():
   t=p.read_text(encoding='utf-8').replace('v=447','v=454')
   t=t.replace('mineapp-v44-fix447-a4-driver-report','mineapp-v45-fix454-loading-photo')
   p.write_text(t,encoding='utf-8')
patch_paths=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
block=r"""
/* FIX454: real loading photo deletion/reselection and active compression marker. */
(function fix454LoadingPhotoReselect(){
 if(window.__fix454LoadingPhoto)return;window.__fix454LoadingPhoto=true;
 const bind=()=>{
  const f=document.getElementById('loadingForm315')||document.getElementById('loadingForm');if(!f)return;
  f.querySelectorAll('input[type=file]').forEach(input=>{
   const row=input.closest('.loadingPhotoRow,[data-loading-photo]');if(!row)return;
   const status=row.querySelector('.loadingPhotoStatus');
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
   if(!input.dataset.fix454Change){
    input.dataset.fix454Change='1';
    input.addEventListener('change',()=>{
     if(!input.files||!input.files[0])return;
     row.dataset.remove='0';row.dataset.photoRemoved='0';
     if(del){del.disabled=false;del.textContent='حذف عکس';}
     if(status){status.textContent='عکس جدید انتخاب شد: '+input.files[0].name;status.style.display='block';}
    });
   }
  });
 };
 const root=document.getElementById('view');
 if(root&&window.MutationObserver)new MutationObserver(bind).observe(root,{childList:true,subtree:true});
 bind();
})();
"""
for p in patch_paths:
 s=p.read_text(encoding='utf-8')
 # Replace any prior FIX452/FIX454 handler block completely, not append duplicate handlers.
 import re
 s=re.sub(r'/\* FIX452[^*]*\*/\s*\(function fix452LoadingPhotoReselect\(\)\{.*?\}\)\(\);',block.strip(),s,count=1,flags=re.S)
 if 'fix454LoadingPhotoReselect' not in s: s += '\n'+block
 p.write_text(s,encoding='utf-8')
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in app_paths})!=1: raise SystemExit("FIX454 app.js mirrors diverged")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in patch_paths})!=1: raise SystemExit("FIX454 patches.js mirrors diverged")
print("FIX454 verified: active FIX318 compression 600px/0.38, actual delete button wired to clear and reopen picker, cache URLs bumped v454, runtime copies synchronized.")
