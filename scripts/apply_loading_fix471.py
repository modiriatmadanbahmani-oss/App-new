from pathlib import Path
import re, hashlib
root=Path('.')
patches=[root/'patches.js',root/'WEB_VERSION/patches.js',root/'app/src/main/assets/www/patches.js']
persist=[root/'persist.js',root/'WEB_VERSION/persist.js',root/'app/src/main/assets/www/persist.js']
sw=[root/'sw.js',root/'WEB_VERSION/sw.js',root/'app/src/main/assets/www/sw.js']
js=r"""
/* FIX471: target the actual loadingForm315 form; one GPS box and robust image saving. */
(function(){
  const previous=window.loadingPage;
  function bindActiveLoadingForm(){
    const form=document.getElementById('loadingForm315');
    if(!form)return;
    const grid=form.querySelector('.fix468GpsGrid');
    if(grid && !form.querySelector('#loadGpsCopy315')){
      const oldLat=grid.querySelector('#loadLat')?.value||'';
      const oldLon=grid.querySelector('#loadLon')?.value||'';
      const oldPair=form.elements.namedItem('GPS محل بارگیری')?.value||'';
      grid.innerHTML='<input type="hidden" name="عرض جغرافیایی GPS" id="loadLat"><input type="hidden" name="طول جغرافیایی GPS" id="loadLon"><div class="fix471GpsWrap" dir="rtl"><label for="loadGpsCopy315">مختصات جغرافیایی محل بارگیری</label><div class="fix471GpsRow" dir="ltr"><input id="loadGpsCopy315" type="text" readonly inputmode="none" placeholder="35.8465307، 50.8961750"><button type="button" id="copyLoadGps315">کپی</button></div><small>عرض جغرافیایی، طول جغرافیایی</small></div>';
      const pair=String(oldPair).trim() || (oldLat&&oldLon?oldLat+'، '+oldLon:'');
      const visible=form.querySelector('#loadGpsCopy315');
      if(visible)visible.value=pair;
    }
  }
  if(typeof previous==='function'&&!previous.__fix471){
    const wrapped=function(){const r=previous.apply(this,arguments);bindActiveLoadingForm();return r};
    wrapped.__fix471=true;window.loadingPage=wrapped;
  }
  window.getLoadGPS=function(){
    const status=document.getElementById('loadGpsStatus');
    if(!navigator.geolocation){if(status)status.textContent='مکان‌یابی در این دستگاه پشتیبانی نمی‌شود';return}
    if(status)status.textContent='در حال دریافت موقعیت دقیق GPS…';
    navigator.geolocation.getCurrentPosition(p=>{
      const lat=Number(p.coords.latitude).toFixed(7),lon=Number(p.coords.longitude).toFixed(7),pair=lat+'، '+lon;
      const form=document.getElementById('loadingForm315');
      if(form){
        const a=form.elements.namedItem('عرض جغرافیایی GPS'),b=form.elements.namedItem('طول جغرافیایی GPS'),c=form.elements.namedItem('GPS محل بارگیری'),v=form.querySelector('#loadGpsCopy315');
        if(a)a.value=lat;if(b)b.value=lon;if(c)c.value=lat+', '+lon;if(v)v.value=pair;
      }
      if(status)status.textContent='مختصات دریافت شد؛ دقت GPS حدود '+Math.round(p.coords.accuracy)+' متر';
      if(typeof appToast==='function')appToast('مختصات GPS ثبت شد');
    },e=>{
      const msg=e&&e.code===1?'مجوز مکان‌یابی رد شده است؛ اجازه مکان را فعال کنید':e&&e.code===2?'موقعیت در دسترس نیست؛ GPS گوشی را روشن کنید':'دریافت GPS زمان‌بر شد؛ دوباره تلاش کنید';
      if(status)status.textContent=msg;if(typeof appToast==='function')appToast(msg);
    },{enableHighAccuracy:true,timeout:30000,maximumAge:0});
  };
  document.addEventListener('click',e=>{
    if(e.target&&e.target.id==='copyLoadGps315'){
      const input=document.getElementById('loadGpsCopy315'),value=String(input?.value||'').trim();
      if(!value){if(typeof appToast==='function')appToast('ابتدا مختصات GPS را دریافت کنید');return}
      const fallback=()=>{input.focus();input.select();input.setSelectionRange(0,input.value.length);try{document.execCommand('copy');if(typeof appToast==='function')appToast('مختصات کپی شد')}catch(_){if(typeof appToast==='function')appToast('مختصات را انتخاب و کپی کنید')}};
      if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(value).then(()=>{if(typeof appToast==='function')appToast('مختصات کپی شد')}).catch(fallback);else fallback();
    }
  });
  const oldReader=window.fileInputsToData;
  window.fileInputsToData=async function(form){
    const out=Object.fromEntries(new FormData(form));
    for(const el of form.querySelectorAll('input[type=file]')){
      if(!el.files||!el.files.length)continue;
      const f=el.files[0];let data='',type=f.type||'application/octet-stream',name=f.name||'attachment';
      try{
        data=await new Promise((resolve,reject)=>{
          const rd=new FileReader();rd.onload=()=>typeof rd.result==='string'&&rd.result.startsWith('data:')?resolve(rd.result):reject(new Error('empty-read'));
          rd.onerror=()=>reject(rd.error||new Error('file-read'));rd.onabort=()=>reject(new Error('file-abort'));
          try{rd.readAsDataURL(f)}catch(err){reject(err)}
        });
      }catch(readErr){
        if(typeof f.arrayBuffer==='function'){
          try{const bytes=new Uint8Array(await f.arrayBuffer());if(!bytes.length)throw new Error('empty-file');let bin='';for(let i=0;i<bytes.length;i+=0x8000)bin+=String.fromCharCode(...bytes.subarray(i,Math.min(i+0x8000,bytes.length)));data='data:'+type+';base64,'+btoa(bin)}catch(_){}
        }
      }
      if(!data)throw new Error('خواندن '+(el.name||'فایل پیوست')+' ناموفق بود؛ عکس را دوباره از گالری انتخاب کنید');
      const isImage=type.startsWith('image/')||/\.(jpe?g|png|webp|heic|heif|bmp)$/i.test(name);
      if(isImage){
        try{
          const im=new Image();
          await new Promise((resolve,reject)=>{im.onload=resolve;im.onerror=()=>reject(new Error('decode'));im.src=data});
          if(im.naturalWidth&&im.naturalHeight){
            const scale=Math.min(1,1400/im.naturalWidth,1400/im.naturalHeight),c=document.createElement('canvas');
            c.width=Math.max(1,Math.round(im.naturalWidth*scale));c.height=Math.max(1,Math.round(im.naturalHeight*scale));
            const ctx=c.getContext('2d');if(!ctx)throw new Error('canvas');
            ctx.drawImage(im,0,0,c.width,c.height);const compressed=c.toDataURL('image/jpeg',0.72);
            if(compressed&&compressed.length>100) {data=compressed;type='image/jpeg';name=name.replace(/\.[^.]+$/,'')+'.jpg'}
          }
        }catch(decodeErr){console.warn('FIX471: image retained without compression; preview decoder may not support source format',decodeErr)}
      }
      const stamp=new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'}).replace(/[\/:]/g,'-').replace(/\s+/g,'_');
      out[el.name]={name:stamp+'_'+name,type,size:Math.round(data.length*0.75),data};
    }
    return out;
  };
  bindActiveLoadingForm();
})();
"""
css=r"""
/* FIX471: single visible GPS coordinate field in the active loading form. */
#loadingForm315 .fix471GpsWrap{grid-column:1/-1!important;width:100%!important;box-sizing:border-box!important}
#loadingForm315 .fix471GpsRow{display:flex!important;gap:8px!important;align-items:stretch!important;width:100%!important}
#loadingForm315 .fix471GpsRow input{flex:1 1 auto!important;min-width:0!important;width:0!important;direction:ltr!important;text-align:center!important;unicode-bidi:isolate!important;font:16px Arial,sans-serif!important}
#loadingForm315 .fix471GpsRow button{flex:0 0 auto!important;white-space:nowrap!important}
#loadingForm315 .fix471GpsWrap small{display:block!important;text-align:right!important}
"""
for p in patches:
    t=p.read_text(encoding='utf-8')
    if 'FIX471: target the actual loadingForm315' not in t:t+='\n'+js+'\n'
    if 'fix471GpsCss' not in t:t+='\n(function(){const s=document.createElement("style");s.id="fix471GpsCss";s.textContent='+repr(css)+';document.head.appendChild(s)})();\n'
    p.write_text(t,encoding='utf-8')
for group,label in [(persist,'persist.js'),(sw,'sw.js')]:
    for p in group:
        t=p.read_text(encoding='utf-8')
        if label=='persist.js':
            t=re.sub(r'(patches\.js\?v=)\d+',r'\g<1>471',t)
            t=re.sub(r'(app\.js\?v=)\d+',r'\g<1>471',t)
        else:
            t=re.sub(r"const CACHE='[^']+';", "const CACHE='mineapp-fix471-active-loading-gps-photo';",t,count=1)
        p.write_text(t,encoding='utf-8')
for group,name in [(patches,'patches.js'),(persist,'persist.js'),(sw,'sw.js')]:
    hashes={hashlib.sha256(p.read_bytes()).hexdigest() for p in group}
    if len(hashes)!=1:raise SystemExit('FIX471 mirror mismatch: '+name)
print('FIX471 applied to active loadingForm315; single GPS field and tolerant photo reader.')
