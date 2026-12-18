from pathlib import Path
import hashlib
ROOT=Path('.')
APPS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']
PATCHES=[ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']
JAVA=ROOT/'app/src/main/java/ir/minemanagement/app/MainActivity.java'
def once(s,old,new,label,p):
 n=s.count(old)
 if n!=1: raise SystemExit(f'{label}: expected one anchor in {p}, found {n}')
 return s.replace(old,new,1)
for p in APPS:
 s=p.read_text(encoding='utf-8')
 s=s.replace('مختصات محل بارگیری (جمع‌وجور)','مختصات جغرافیایی محل بارگیری')
 old_gps='<div style="grid-column:1/-1"><label>۸. مختصات جغرافیایی محل بارگیری</label><div style="display:flex;gap:6px;align-items:center"><input name="عرض جغرافیایی GPS" id="loadLat" placeholder="عرض جغرافیایی" style="min-width:0;flex:1"><input name="طول جغرافیایی GPS" id="loadLon" placeholder="طول جغرافیایی" style="min-width:0;flex:1"><button type="button" onclick="getLoadGPS()" style="white-space:nowrap">دریافت GPS</button></div><small id="loadGpsStatus"></small><input type="hidden" name="GPS محل بارگیری" id="loadgps"></div>'
 new_gps='<div style="grid-column:1/-1"><label>۸. مختصات جغرافیایی محل بارگیری</label><div class="fix468GpsGrid" dir="ltr"><div><label for="loadLat">عرض جغرافیایی (Latitude)</label><input name="عرض جغرافیایی GPS" id="loadLat" inputmode="decimal" placeholder="مثلاً 35.8467609" readonly dir="ltr"></div><div><label for="loadLon">طول جغرافیایی (Longitude)</label><input name="طول جغرافیایی GPS" id="loadLon" inputmode="decimal" placeholder="مثلاً 50.8963678" readonly dir="ltr"></div></div><button type="button" onclick="getLoadGPS()">دریافت مختصات دقیق GPS</button><small id="loadGpsStatus"></small><input type="hidden" name="GPS محل بارگیری" id="loadgps"></div>'
 if old_gps in s: s=once(s,old_gps,new_gps,'GPS form',p)
 elif new_gps not in s: s=s.replace('<label>۸. مختصات محل بارگیری (GPS)</label>','<label>۸. مختصات جغرافیایی محل بارگیری</label>')
 empty='<div><label>۱۱. وزن خالی ماشین (کیلوگرم)</label><input name="وزن خالی" id="empty315" type="number" min="0" step="1" style="width:100%"></div>'
 gross='<div><label>۱۲. وزن ناخالص (کیلوگرم)</label><input name="وزن ناخالص" id="gross315" type="number" min="0" step="1" style="width:100%"></div>'
 if empty in s and gross in s: s=s.replace(empty+'\n      '+gross,gross.replace('۱۲.','۱۱.')+'\n      '+empty.replace('۱۱.','۱۲.'),1)
 elif gross.replace('۱۲.','۱۱.') not in s or empty.replace('۱۱.','۱۲.') not in s: raise SystemExit(f'FIX468 weight field anchors missing in {p}')
 start=s.rfind('window.onMineLocation=function(lat,lon,accuracy){')
 if start<0: raise SystemExit(f'FIX468 onMineLocation callback missing in {p}')
 end=s.find('\n  };',start)
 if end<0: raise SystemExit(f'FIX468 onMineLocation callback end missing in {p}')
 end+=len('\n  };')
 callback="""window.onMineLocation=function(lat,lon,accuracy){
 const latitude=Number(lat),longitude=Number(lon),acc=Number(accuracy),status=document.getElementById('loadGpsStatus');
 if(!Number.isFinite(latitude)||!Number.isFinite(longitude)||latitude < -90||latitude > 90||longitude < -180||longitude > 180){if(status)status.textContent='مختصات دریافتی معتبر نیست؛ دوباره GPS را دریافت کنید.';return;}
 if(!Number.isFinite(acc)||acc>15){if(status)status.textContent='دقت GPS کافی نیست ('+Math.round(acc||0)+' متر). در فضای باز دوباره تلاش کنید؛ مختصات ثبت نشد.';return;}
 const latText=latitude.toFixed(7),lonText=longitude.toFixed(7),a=document.getElementById('loadLat'),b=document.getElementById('loadLon'),c=document.getElementById('loadgps');
 if(a){a.value=latText;a.setAttribute('dir','ltr');a.style.direction='ltr';}
 if(b){b.value=lonText;b.setAttribute('dir','ltr');b.style.direction='ltr';}
 if(c)c.value=latText+', '+lonText;
 if(status)status.textContent='مختصات اعشاری ثبت شد؛ دقت GPS حدود '+Math.round(acc)+' متر. ترتیب: عرض، طول.';
 if(typeof appToast==='function')appToast('مختصات GPS ثبت شد');
 };"""
 s=s[:start]+callback+s[end:]
 gstart=s.rfind('window.getLoadGPS=function(){')
 if gstart<0: raise SystemExit(f'FIX468 getLoadGPS missing in {p}')
 gend=s.find('\n  };',gstart)
 if gend<0: raise SystemExit(f'FIX468 getLoadGPS end missing in {p}')
 gend+=len('\n  };')
 gpsfn="""window.getLoadGPS=function(){
 const status=document.getElementById('loadGpsStatus');if(status)status.textContent='در حال دریافت مختصات از GPS گوشی…';
 try{if(window.MineGeo&&typeof window.MineGeo.requestLocation==='function'){window.MineGeo.requestLocation();return;}}catch(e){console.warn('Native GPS unavailable; trying browser GPS',e);}
 if(navigator.geolocation&&typeof navigator.geolocation.getCurrentPosition==='function'){
 navigator.geolocation.getCurrentPosition(p=>window.onMineLocation(p.coords.latitude,p.coords.longitude,p.coords.accuracy),
 e=>window.onMineLocationError(e&&e.code===1?'مجوز مکان‌یابی رد شده است؛ اجازه مکان را در تنظیمات گوشی فعال کنید':e&&e.code===2?'موقعیت در دسترس نیست؛ GPS گوشی را روشن کنید':'دریافت GPS ناموفق بود؛ دوباره تلاش کنید'),
 {enableHighAccuracy:true,timeout:25000,maximumAge:0});
 }else window.onMineLocationError('مکان‌یابی در این دستگاه در دسترس نیست');
 };"""
 s=s[:gstart]+gpsfn+s[gend:]
 s=s.replace("['مختصات GPS',[val('عرض جغرافیایی GPS'),val('طول جغرافیایی GPS')].filter(Boolean).join(' ، ')]","['مختصات GPS (عرض، طول)',[val('عرض جغرافیایی GPS'),val('طول جغرافیایی GPS')].filter(Boolean).join('\\u200E, \\u200E')]")
 bt=chr(96); dollar=chr(36)
 # GPS digits are joined with LRM markers above to preserve their order in RTL layouts.
 s=s.replace("document.body.appendChild(overlay);\n    overlay.querySelector('.lp-back')","document.body.appendChild(overlay);overlay.style.display='flex';overlay.style.visibility='visible';overlay.scrollTop=0;\n    overlay.querySelector('.lp-back')",1)
 s=s.replace('در حافظه داخلی و داخل پوشه modiriat.madan.bahmani ذخیره می‌شود.','در پوشه modiriat.madan در حافظه گوشی یا فضای ابری انتخاب‌شده ذخیره می‌شود.')
 s=s.replace('ذخیره پشتیبان در پوشه modiriat.madan.bahmani','ذخیره پشتیبان در پوشه modiriat.madan')
 s=s.replace('پوشه modiriat.madan.bahmani','پوشه modiriat.madan')
 preview_js = """
/* FIX468: make the loading preview button invoke the form handler explicitly in Android WebView. */
(function(){
 const previous=window.loadingPage;
 if(typeof previous!=='function'||previous.__fix468Preview)return;
 const wrapped=function(){
  const result=previous.apply(this,arguments);
  const form=document.getElementById('loadingForm315');
  const button=form&&form.querySelector('button.save[type="submit"]');
  if(button&&!button.dataset.fix468Preview){
   button.dataset.fix468Preview='1';
   button.type='button';
   button.addEventListener('click',function(event){
    event.preventDefault();
    if(typeof form.reportValidity==='function'&&!form.reportValidity())return;
    if(typeof form.onsubmit==='function'){
     Promise.resolve(form.onsubmit.call(form,{preventDefault:function(){}})).catch(function(error){
      console.error('FIX468 preview click failed',error);
      if(typeof appToast==='function')appToast('ساخت پیش‌نمایش ناموفق بود؛ اطلاعات فرم را بررسی کنید');
     });
    }
   });
  }
  return result;
 };
 wrapped.__fix468Preview=true;
 window.loadingPage=wrapped;
})();
"""
 if 'FIX468: make the loading preview button' not in s: s+='\\n'+preview_js+'\\n'
 p.write_text(s,encoding='utf-8')
if not JAVA.is_file(): raise SystemExit('FIX468 MainActivity.java missing')
JAVA.write_text(JAVA.read_text(encoding='utf-8').replace('modiriat.madan.bahmani','modiriat.madan'),encoding='utf-8')
css="""/* FIX468: canonical decimal GPS display and readable GPS field layout */
#loadingForm315 .fix468GpsGrid{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:100%;margin:8px 0}
#loadingForm315 .fix468GpsGrid>div{min-width:0}
#loadingForm315 .fix468GpsGrid label{display:block;text-align:right;font:13px Tahoma,sans-serif;margin:4px 0}
#loadingForm315 .fix468GpsGrid input{width:100%;min-width:0;box-sizing:border-box;direction:ltr!important;unicode-bidi:isolate!important;text-align:center!important;font:16px Arial,Tahoma,sans-serif}
#loadingForm315 #loadGpsStatus{display:block;margin:6px 0;line-height:1.7}
#loadingForm315>div{min-width:0;box-sizing:border-box}
@media(max-width:520px){#loadingForm315 .fix468GpsGrid{grid-template-columns:1fr}}
#loadingA4Confirm .lp-field span[dir=ltr]{direction:ltr!important;unicode-bidi:isolate!important;text-align:left!important;font-family:Arial,Tahoma,sans-serif}
"""
for p in PATCHES:
 if not p.is_file(): raise SystemExit(f'Missing runtime patch file: {p}')
 t=p.read_text(encoding='utf-8')
 if 'FIX468: canonical decimal GPS display' not in t:
  t+='\n(function(){if(document.getElementById("fix468GpsCss"))return;const st=document.createElement("style");st.id="fix468GpsCss";st.textContent='+repr(css)+';document.head.appendChild(st)})();\n'
 p.write_text(t,encoding='utf-8')
for group,label in [(APPS,'app.js'),(PATCHES,'patches.js')]:
 if len({hashlib.sha256(p.read_bytes()).hexdigest() for p in group})!=1: raise SystemExit(f'FIX468 {label} mirrors differ')
print('FIX468 applied: decimal GPS, native GPS first, gross then empty, LTR preview GPS and modiriat.madan backup folder.')
