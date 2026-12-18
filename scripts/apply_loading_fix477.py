from pathlib import Path
import hashlib

ROOT=Path('.')
MIRRORS=[ROOT/'app.js',ROOT/'WEB_VERSION/app.js',ROOT/'app/src/main/assets/www/app.js']

# The JPG is drawn from the same record as the confirmation sheet, then saved
# through the already-existing, working Android MediaStore JPG bridge.
HELPER = r"""
  window.makeLoadingPreviewImage = async function(r){
    const W=1240,H=1754,P=34,canvas=document.createElement('canvas');
    canvas.width=W;canvas.height=H;
    const c=canvas.getContext('2d');
    if(!c)throw new Error('ساخت تصویر در گوشی پشتیبانی نمی‌شود');
    c.fillStyle='#fff';c.fillRect(0,0,W,H);
    c.strokeStyle='#c5ccc8';c.lineWidth=2;c.strokeRect(10,10,W-20,H-20);
    const round=(x,y,w,h,rad,fill,stroke)=>{
      c.beginPath();c.roundRect(x,y,w,h,rad);
      if(fill){c.fillStyle=fill;c.fill()}
      if(stroke){c.strokeStyle=stroke;c.lineWidth=2;c.stroke()}
    };
    const fit=(s,max,font)=>{
      s=String(s??'—');c.font=font;
      while(c.measureText(s).width>max&&s.length>4)s=s.slice(0,-2)+'…';
      return s;
    };
    const fa=s=>String(s??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
    const val=(...keys)=>{for(const k of keys){const v=r&&r[k];if(v!==undefined&&v!==null&&String(v).trim()!=='')return String(v).trim()}return '—'};
    const imgData=v=>typeof v==='string'?(v.startsWith('data:image/')?v:''):(v&&typeof v==='object'&&typeof (v.data||v.base64)==='string'?(v.data||v.base64):'');
    const drawImg=async(src,x,y,w,h)=>{
      if(!src)return;
      try{const im=new Image();await new Promise((ok,no)=>{im.onload=ok;im.onerror=no;im.src=src});
        const scale=Math.min(w/im.width,h/im.height),dw=im.width*scale,dh=im.height*scale;
        c.drawImage(im,x+(w-dw)/2,y+(h-dh)/2,dw,dh);
      }catch(e){}
    };
    round(30,28,W-60,148,18,'#0b3525');
    c.direction='rtl';c.textAlign='center';c.fillStyle='#fff';
    c.font='bold 43px Tahoma';c.fillText('گزارش ثبت بارگیری و حمل',W/2,91);
    c.font='23px Tahoma';c.fillText('سامانه مدیریت معادن هوشمند',W/2,139);
    c.fillStyle='#172d25';c.textAlign='right';c.font='bold 31px Tahoma';c.fillText('مشخصات بارگیری',W-P,224);
    const fields=[
      ['نام معدن',val('معدن')],['نام و نام خانوادگی راننده',val('نام و نام خانوادگی راننده','نام راننده')],
      ['شماره تلفن راننده',val('شماره تلفن راننده')],['مدل خودرو',val('مدل خودرو')],
      ['نوع بار',val('نوع بار')],['مقصد بار',val('مقصد بارگیری')],
      ['تاریخ',val('تاریخ')],['ساعت',val('ساعت')],
      ['مختصات GPS (عرض، طول)',[val('عرض جغرافیایی GPS'),val('طول جغرافیایی GPS')].join(' ، ')],
      ['وزن بار ارسالی',val('وزن بار','وزن خالص')]
    ];
    const gap=14,cardW=(W-2*P-gap)/2,cardH=86,startY=245;
    fields.forEach((f,i)=>{
      const col=i%2,row=Math.floor(i/2),x=P+col*(cardW+gap),y=startY+row*(cardH+gap);
      round(x,y,cardW,cardH,13,'#f7f8f7','#c7ceca');
      c.direction='rtl';c.textAlign='right';c.fillStyle='#172d25';c.font='bold 21px Tahoma';
      c.fillText(fit(f[0],cardW-28,'bold 21px Tahoma'),x+cardW-16,y+31);
      c.direction='rtl';c.textAlign='left';c.fillStyle='#303a35';c.font='22px Tahoma';
      c.fillText(fit(f[1],cardW-28,'22px Tahoma'),x+14,y+66);
    });
    let y=startY+5*(cardH+gap)+7;
    const weights=[['وزن ناخالص',val('وزن ناخالص')],['وزن خالی',val('وزن خالی')],['وزن خالص بار',val('وزن بار')]];
    const wg=14,ww=(W-2*P-2*wg)/3;
    weights.forEach((w,i)=>{
      const x=P+i*(ww+wg);round(x,y,ww,112,13,'#fff','#c7ceca');
      c.direction='rtl';c.textAlign='center';c.fillStyle='#172d25';c.font='bold 23px Tahoma';
      c.fillText(w[0],x+ww/2,y+42);c.font='24px Tahoma';c.fillText(fa(w[1])+' کیلوگرم',x+ww/2,y+82);
    });
    y+=139;c.direction='rtl';c.textAlign='right';c.fillStyle='#172d25';c.font='bold 31px Tahoma';c.fillText('پلاک کامیون',W-P,y);
    y+=14;
    const plateW=500,plateH=plateW*221/750,plateX=(W-plateW)/2,plateY=y;
    await drawImg(new URL('images/iran-plate-template.webp',location.href).href,plateX,plateY,plateW,plateH);
    const old=String(r['شماره پلاک']||'').trim().split(/\s+/);
    const p=[r.plateLeft||old[0]||'',r.plateLetter||old[1]||'',r.plateMiddle||old[2]||'',r.plateRight||old[3]||''];
    c.direction='ltr';c.textAlign='center';c.fillStyle='#050505';
    c.font='bold 48px Tahoma';c.fillText(fa(p[0]),plateX+plateW*.245,plateY+plateH*.59);
    c.fillText(p[1],plateX+plateW*.41,plateY+plateH*.59);
    c.fillText(fa(p[2]),plateX+plateW*.635,plateY+plateH*.59);
    c.save();c.beginPath();c.rect(plateX+plateW*.79,plateY+plateH*.18,plateW*.105,plateH*.68);c.clip();
    c.font='bold 35px Tahoma';c.fillText(fa(p[3]),plateX+plateW*.845,plateY+plateH*.68);c.restore();
    y+=plateH+32;c.direction='rtl';c.textAlign='right';c.fillStyle='#172d25';c.font='bold 31px Tahoma';c.fillText('تصاویر مدارک بارگیری',W-P,y);
    y+=17;const photoGap=18,photoW=(W-2*P-photoGap)/2,photoH=260;
    const photos=[['عکس بارگیری',imgData(r['عکس بارگیری']||r['تصویر بارگیری'])],['عکس برگه باسکول',imgData(r['عکس قبض باسکول']||r['عکس برگه باسکول']||r['عکس باسکول'])]];
    for(let i=0;i<2;i++){
      const x=P+i*(photoW+photoGap);round(x,y,photoW,photoH,13,'#fff','#c7ceca');
      c.direction='rtl';c.textAlign='center';c.fillStyle='#172d25';c.font='bold 23px Tahoma';c.fillText(photos[i][0],x+photoW/2,y+36);
      if(photos[i][1])await drawImg(photos[i][1],x+15,y+48,photoW-30,photoH-60);
      else{c.fillStyle='#89938d';c.font='21px Tahoma';c.fillText('تصویری ثبت نشده است',x+photoW/2,y+155)}
    }
    y+=photoH+18;const signW=photoW,signH=142;
    for(let i=0;i<2;i++){
      const x=P+i*(signW+photoGap);round(x,y,signW,signH,13,'#fff','#c7ceca');
      c.direction='rtl';c.textAlign='right';c.fillStyle='#172d25';c.font='bold 22px Tahoma';
      c.fillText(i===0?'امضای راننده':'امضای مدیریت معدن',x+signW-16,y+34);
      if(i===0&&imgData(r['امضاء راننده']))await drawImg(imgData(r['امضاء راننده']),x+16,y+43,signW-32,82);
      else{c.strokeStyle='#777';c.setLineDash([2,4]);c.beginPath();c.moveTo(x+16,y+112);c.lineTo(x+signW-16,y+112);c.stroke();c.setLineDash([])}
    }
    c.direction='rtl';c.textAlign='center';c.fillStyle='#777';c.font='16px Tahoma';c.fillText('گزارش سامانه مدیریت معادن هوشمند',W/2,H-25);
    return canvas.toDataURL('image/jpeg',.94);
  };
"""

for p in MIRRORS:
    s=p.read_text(encoding='utf-8')
    if 'window.makeLoadingPreviewImage = async function(r)' not in s:
        anchor='  function showPreview(data,onSave,record){'
        if s.count(anchor)!=1: raise SystemExit(f'{p}: showPreview anchor count {s.count(anchor)}')
        s=s.replace(anchor,HELPER+'\n'+anchor,1)
    start=s.find("    overlay.querySelector('.lp-save').onclick=()=>{")
    end=s.find("  window.loadingPage=function(editIndex=-1){",start)
    if start<0 or end<0: raise SystemExit(f'{p}: preview-save handler boundaries not found')
    replacement=r"""
    overlay.querySelector('.lp-save').onclick=async()=>{
      const button=overlay.querySelector('.lp-save');
      if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function'){
        appToast('ذخیره تصویر در گالری این نسخه پشتیبانی نمی‌شود');return;
      }
      button.disabled=true;button.textContent='در حال ساخت و ذخیره عکس…';
      try{
        const dataUrl=await window.makeLoadingPreviewImage(record);
        const comma=dataUrl.indexOf(',');
        if(comma<0)throw new Error('ساخت JPG ناموفق بود');
        const base64=dataUrl.slice(comma+1);
        const requestId='loading-preview-jpg-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        const saved=await new Promise(resolve=>{
          window._mineJpgSaveWaiters=window._mineJpgSaveWaiters||{};
          window._mineJpgSaveWaiters[requestId]=resolve;
          try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId);}
          catch(e){delete window._mineJpgSaveWaiters[requestId];resolve(false);return;}
          setTimeout(()=>{
            if(window._mineJpgSaveWaiters&&window._mineJpgSaveWaiters[requestId]){
              delete window._mineJpgSaveWaiters[requestId];resolve(false);
            }
          },60000);
        });
        if(!saved)throw new Error('ذخیره عکس در گالری تأیید نشد؛ اطلاعات بارگیری هنوز ثبت نشده است');
        overlay.remove();appToast('عکس پیش‌نمایش در گالری ذخیره شد');
        onSave();
      }catch(e){
        console.error('Loading preview JPG save failed',e);
        button.disabled=false;button.textContent='بله، ذخیره نهایی';
        appToast(e&&e.message?e.message:'ذخیره عکس ناموفق بود؛ اطلاعات بارگیری ثبت نشد');
      }
    };
  }
"""
    s=s[:start]+replacement+s[end:]
    # Native GPS errors now reliably trigger the browser geolocation fallback.
    marker='  const oldLocationError=window.onMineLocationError;'
    wrapper="""  const oldLocationError=window.onMineLocationError;
  const originalLoadGPS=window.getLoadGPS;
  window.getLoadGPS=function(){
    nativeLocationPending=true;browserFallbackUsed=false;
    if(typeof originalLoadGPS==='function')originalLoadGPS();
    else window.onMineLocationError('مکان‌یابی در دسترس نیست');
  };
"""
    if 'const originalLoadGPS=window.getLoadGPS;' not in s:
        if s.count(marker)!=1: raise SystemExit(f'{p}: GPS wrapper anchor count {s.count(marker)}')
        s=s.replace(marker,wrapper,1)
    # Accept a still-useful real fix up to 50m; the UI continues to show reported accuracy.
    target="if(!Number.isFinite(acc)||acc>15){if(status)status.textContent='دقت GPS کافی نیست ('+Math.round(acc||0)+' متر). در فضای باز دوباره تلاش کنید؛ مختصات ثبت نشد.';return;}"
    repl="if(!Number.isFinite(acc)||acc>50){if(status)status.textContent='دقت GPS کافی نیست ('+Math.round(acc||0)+' متر). در فضای باز دوباره تلاش کنید؛ مختصات ثبت نشد.';return;}"
    if target in s:s=s.replace(target,repl,1)
    # Mark native/browser request complete only after validated coordinates are copied into form fields.
    done=" const latText=latitude.toFixed(7),lonText=longitude.toFixed(7),a=document.getElementById('loadLat')"
    if done in s and 'nativeLocationPending=false;browserFallbackUsed=false;\n const latText=' not in s:
        s=s.replace(done," nativeLocationPending=false;browserFallbackUsed=false;\n"+done,1)
    # Explicitly copy the visible coordinates into the record before preview/save.
    form_anchor="let r=await fileInputsToData(form);if(editing){"
    form_repl="""let r=await fileInputsToData(form);
      const gpsLat=String(form.elements.namedItem('عرض جغرافیایی GPS')?.value||'').trim();
      const gpsLon=String(form.elements.namedItem('طول جغرافیایی GPS')?.value||'').trim();
      r['عرض جغرافیایی GPS']=gpsLat;r['طول جغرافیایی GPS']=gpsLon;
      r['GPS محل بارگیری']=[gpsLat,gpsLon].filter(Boolean).join(', ');
      if(editing){"""
    if 'const gpsLat=String(form.elements.namedItem' not in s:
        if s.count(form_anchor)!=1: raise SystemExit(f'{p}: form GPS copy anchor count {s.count(form_anchor)}')
        s=s.replace(form_anchor,form_repl,1)
    p.write_text(s,encoding='utf-8')

# Improve the native Android location provider strategy: GPS + network, prefer <=30m,
# otherwise use the best fresh fix <=50m at timeout rather than returning nothing.
java=ROOT/'app/src/main/java/ir/minemanagement/app/MainActivity.java'
j=java.read_text(encoding='utf-8')
start=j.find('  void requestNativeLocation(){')
end=j.find('  void sendNativeLocation(Location l){',start)
if start<0 or end<0: raise SystemExit('MainActivity requestNativeLocation boundaries not found')
native=r"""  void requestNativeLocation(){
    try{
      if(Build.VERSION.SDK_INT>=23 && checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED &&
         checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)!=PackageManager.PERMISSION_GRANTED){
        web.evaluateJavascript("window.onMineLocationError && window.onMineLocationError('مجوز مکان‌یابی داده نشده است')",null);return;
      }
      LocationManager lm=(LocationManager)getSystemService(Context.LOCATION_SERVICE);
      if(lm==null)throw new Exception("location-manager-null");
      final Handler handler=new Handler(Looper.getMainLooper());
      final AtomicBoolean finished=new AtomicBoolean(false);
      final Location[] best={null};
      final LocationListener listener=new LocationListener(){
        @Override public void onLocationChanged(Location l){
          if(l==null||!l.hasAccuracy()||l.getAccuracy()>50f)return;
          if(best[0]==null||l.getAccuracy()<best[0].getAccuracy())best[0]=new Location(l);
          if(l.getAccuracy()<=30f&&finished.compareAndSet(false,true)){
            try{lm.removeUpdates(this);}catch(Exception ignored){}
            handler.removeCallbacksAndMessages(null);
            sendNativeLocation(l);
          }
        }
        @Override public void onProviderEnabled(String p){}
        @Override public void onProviderDisabled(String p){}
        @Override public void onStatusChanged(String p,int s,android.os.Bundle b){}
      };
      boolean requested=false;
      for(String provider:new String[]{LocationManager.GPS_PROVIDER,LocationManager.NETWORK_PROVIDER}){
        try{
          if(lm.isProviderEnabled(provider)){
            lm.requestLocationUpdates(provider,1000,0,listener,Looper.getMainLooper());
            requested=true;
          }
        }catch(SecurityException denied){throw denied;}catch(Exception ignored){}
      }
      if(!requested)throw new Exception("no-provider");
      handler.postDelayed(()->{
        if(finished.compareAndSet(false,true)){
          try{lm.removeUpdates(listener);}catch(Exception ignored){}
          if(best[0]!=null&&best[0].hasAccuracy()&&best[0].getAccuracy()<=50f)sendNativeLocation(best[0]);
          else web.evaluateJavascript("window.onMineLocationError && window.onMineLocationError('موقعیت دقیق دریافت نشد؛ GPS را روشن کنید و در فضای باز دوباره تلاش کنید')",null);
        }
      },25000);
    }catch(Exception e){
      android.util.Log.e("MineGeo","location request failed",e);
      web.evaluateJavascript("window.onMineLocationError && window.onMineLocationError('دریافت مختصات از گوشی ناموفق بود؛ مجوز مکان و روشن بودن GPS را بررسی کنید')",null);
    }
  }
"""
j=j[:start]+native+j[end:]
# Remove the unused experimental hidden-WebView JPG method from FIX476; use the app's established saveJpgWithCallback bridge instead.
method_start=j.find('    @JavascriptInterface public void saveHtmlAsJpg(String html,String filename,String requestId){')
if method_start>=0:
    method_end=j.find('    @JavascriptInterface public void saveText(String text,String filename){',method_start)
    if method_end<0: raise SystemExit('Unused saveHtmlAsJpg end boundary missing')
    j=j[:method_start]+j[method_end:]
java.write_text(j,encoding='utf-8')

hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in MIRRORS}
if len(hashes)!=1: raise SystemExit('Runtime mirrors are not synchronized after FIX477')
print('FIX477 applied: reliable GPS fallback/provider selection, explicit GPS record mapping, and gallery JPG save via established Android callback bridge.')
