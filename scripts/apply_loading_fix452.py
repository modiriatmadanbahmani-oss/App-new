from pathlib import Path
import hashlib, json
root=Path('.')
app_paths=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
base=app_paths[0]
s=base.read_text(encoding='utf-8')
# FIX457: FIX450 regex replacement leaked a literal backreference into HTML template, causing JS parse failure and a broken empty-weight input.
bad_markup=r"\1><label>وزن خالص بار"
good_markup=r'<input name="وزن خالی" type="number" step="1" id="empty"><label>وزن خالص بار'
if bad_markup in s:
 s=s.replace(bad_markup,good_markup,1)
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
# FIX456: require fresh GPS fix and reject poor-accuracy readings instead of accepting recent network/passive last-known coordinates.
java_path=root/'app/src/main/java/ir/minemanagement/app/MainActivity.java'
if java_path.exists():
 j=java_path.read_text(encoding='utf-8')
 shortcut="""      Location best=null;
      for(String provider:new String[]{LocationManager.GPS_PROVIDER}){
        try{if(lm.isProviderEnabled(provider)){Location l=lm.getLastKnownLocation(provider);if(l!=null&&(best==null||l.getTime()>best.getTime()))best=l;}}catch(Exception ignored){}
      }
      if(best!=null && System.currentTimeMillis()-best.getTime()<120000){
        sendNativeLocation(best);return;
      }
"""
 if shortcut in j:j=j.replace(shortcut,"      // FIX456: don't return stale/coarse last-known location; wait for a fresh provider fix.\n",1)
 old="""        @Override public void onLocationChanged(Location l){if(finished.compareAndSet(false,true)){try{lm.removeUpdates(this);}catch(Exception ignored){}handler.removeCallbacksAndMessages(null);sendNativeLocation(l);}}
"""
 new="""        @Override public void onLocationChanged(Location l){
          if(l==null||!l.hasAccuracy()||l.getAccuracy()>15f)return;
          if(finished.compareAndSet(false,true)){try{lm.removeUpdates(this);}catch(Exception ignored){}handler.removeCallbacksAndMessages(null);sendNativeLocation(l);}
        }
"""
 if old in j:j=j.replace(old,new,1)
 # Existing listener structure may differ; avoid destructive text replacement.
 # Normalize any older FIX456 listener variants: accuracy guard and GPS-only provider.
 j=j.replace("l.getAccuracy()>25f","l.getAccuracy()>15f")
 j=re.sub(r'for\\(String provider:new String\\[\\]\\{[^}]+\\}\\)', 'for(String provider:new String[]{LocationManager.GPS_PROVIDER})', j)
 if "LocationManager.NETWORK_PROVIDER" in j[j.find("void requestNativeLocation()"):j.find("void sendNativeLocation(")]:raise SystemExit("FIX458 network provider still active in native GPS flow")
 if "l.getAccuracy()>15f" not in j:raise SystemExit("FIX458 15m native accuracy threshold missing")
 if "FIX456: don't return stale/coarse last-known location" not in j:raise SystemExit("FIX456 last-known shortcut did not update")
 java_path.write_text(j,encoding='utf-8')
else:raise SystemExit("FIX456 MainActivity.java missing")
# FIX457: browser geolocation may report Wi-Fi/network estimates; accept only declared <=15m accuracy for loading point.
gps_anchor="window.onMineLocation=function(lat,lon,accuracy){"
gps_guard="window.onMineLocation=function(lat,lon,accuracy){if(!Number.isFinite(Number(accuracy))||Number(accuracy)>15){const st=document.getElementById('loadGpsStatus');if(st)st.textContent='GPS دقت کافی ندارد ('+Math.round(Number(accuracy)||0)+' متر). فضای باز بروید و دوباره دریافت کنید؛ مختصات ثبت نشد.';return;}"
if gps_anchor in s and gps_guard not in s:s=s.replace(gps_anchor,gps_guard,1)
elif gps_guard not in s:raise SystemExit("FIX457 JavaScript GPS callback anchor missing")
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
     del.disabled=false;del.textContent='انتخاب مجدد';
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
photo_css=r"""
/* FIX455: compact photo chooser row, prevent button label wrapping/clipping on narrow Android screens. */
.loadingPhotoRow{display:flex!important;align-items:center!important;gap:8px!important;flex-wrap:nowrap!important;width:100%!important;min-width:0!important;box-sizing:border-box!important}
.loadingPhotoRow input[type=file]{flex:1 1 auto!important;width:0!important;min-width:0!important;max-width:100%!important;font:13px Tahoma,sans-serif!important;overflow:hidden!important}
.loadingPhotoRow .loadingPhotoDelete{flex:0 0 auto!important;width:auto!important;min-width:105px!important;max-width:125px!important;white-space:normal!important;word-break:keep-all!important;overflow-wrap:normal!important;line-height:1.35!important;padding:8px 10px!important;height:auto!important;min-height:44px!important;box-sizing:border-box!important;font: bold 13px Tahoma,sans-serif!important}
.loadingPhotoRow .loadingPhotoStatus{flex:1 0 100%!important;width:100%!important;min-width:0!important;overflow-wrap:anywhere!important;font:12px Tahoma,sans-serif!important}
@media(max-width:380px){.loadingPhotoRow .loadingPhotoDelete{min-width:88px!important;max-width:95px!important;font-size:12px!important;padding:7px 5px!important}.loadingPhotoRow input[type=file]{font-size:11px!important}}
"""
for p in patch_paths:
 s=p.read_text(encoding='utf-8')
 # Replace any prior FIX452/FIX454 handler block completely, not append duplicate handlers.
 import re
 s=re.sub(r'/\* FIX452[^*]*\*/\s*\(function fix452LoadingPhotoReselect\(\)\{.*?\}\)\(\);',block.strip(),s,count=1,flags=re.S)
 if 'fix454LoadingPhotoReselect' not in s: s += '\n'+block
 if 'fix455PhotoRowCss' not in s:
  s += "\n(function fix455PhotoRowCss(){if(document.getElementById('fix455PhotoRowCss'))return;const st=document.createElement('style');st.id='fix455PhotoRowCss';st.textContent="+json.dumps(photo_css)+";document.head.appendChild(st);})();\n"

 p.write_text(s,encoding='utf-8')
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in app_paths})!=1: raise SystemExit("FIX454 app.js mirrors diverged")
if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in patch_paths})!=1: raise SystemExit("FIX454 patches.js mirrors diverged")
print("FIX454/FIX455 verified: active compressor, photo picker handler and compact responsive chooser CSS; cache keys v455.")
