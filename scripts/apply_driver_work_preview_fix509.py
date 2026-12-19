from pathlib import Path
ROOT=Path('.')
PATCH=r"""
/* FIX511: capture the real active workForm submit before legacy handlers. */
(function(){
 if(window.__FIX510_DRIVER_WORK_PREVIEW__)return;
 window.__FIX510_DRIVER_WORK_PREVIEW__=true;
 let pending=null,formHtml='';
 const viewRoot=()=>document.getElementById('view');
 const toast=m=>window.appToast?window.appToast(m):alert(m);
 const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 function install(){
  if(typeof window.refreshWorkForm!=='function'||window.refreshWorkForm.__fix510)return;
  const old=window.refreshWorkForm;
  const wrapped=function(){
   const out=old.apply(this,arguments),f=document.getElementById('workForm');
   if(f&&!f.__fix510){f.__fix510=true;f.onsubmit=async e=>{
    e.preventDefault();const form=e.currentTarget,btn=form.querySelector('button.save');
    if(btn){btn.disabled=true;btn.textContent='در حال آماده‌سازی پیش‌نمایش...'}
    try{
     const r=typeof window.fileInputsToData==='function'?await window.fileInputsToData(form):Object.fromEntries(new FormData(form));
     r['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||r['امضاء روزانه راننده']||'';
     const unit=String(r['نوع توافق']||''),mins=window.driverWorkMinutes?window.driverWorkMinutes(r):0,rate=window.driverNumeric?window.driverNumeric(r['مبلغ قرارداد']):Number(r['مبلغ قرارداد']||0);
     if(!r['نام راننده']){toast('ابتدا راننده را انتخاب کنید');return}
     if(unit.includes('ساعتی')&&rate<=0){toast('مبلغ توافق ساعتی معتبر نیست؛ قرارداد راننده را بررسی کنید');return}
     if(unit.includes('ساعتی')&&mins<=0&&!String(r['مرخصی']||'').trim()){toast('ساعت شروع و پایان را بررسی کنید');return}
     r['کارکرد خالص (دقیقه)']=mins;r['کارکرد خالص']=Math.floor(mins/60)+' ساعت و '+mins%60+' دقیقه';
     r['مبلغ کارکرد برآوردی']=unit.includes('ساعتی')?Math.round(mins/60*rate):(window.driverNumeric?window.driverNumeric(r['مبلغ کارکرد برآوردی']):Number(r['مبلغ کارکرد برآوردی']||0));
     r['کسر صبحانه اعمال شود']=document.getElementById('applyBreakfastDeduction')?.checked?'بله':'خیر';
     r['کسر ناهار اعمال شود']=document.getElementById('applyLunchDeduction')?.checked?'بله':'خیر';
     const root=viewRoot();if(!root)throw Error('صفحه اصلی نمایش برنامه پیدا نشد');
     pending=r;formHtml=root.innerHTML;showPreview();
    }catch(err){console.error('FIX510 preview',err);toast('آماده‌سازی پیش‌نمایش ناموفق بود: '+(err.message||'خطای نامشخص'))}
    finally{if(btn&&btn.isConnected){btn.disabled=false;btn.textContent='ذخیره کارکرد'}}
   }}
   return out;
  };
  wrapped.__fix510=true;window.refreshWorkForm=wrapped;
 }
 function showPreview(){
  const root=viewRoot();if(!root)throw Error('صفحه نمایش برنامه پیدا نشد');
  const r=pending,fields=Object.entries(r).filter(([k,v])=>!k.startsWith('_')&&k!=='امضاء روزانه راننده'&&v!==''&&v!=null&&!k.includes('اعمال شود'));
  const gps=r['مختصات GPS']||[r['عرض جغرافیایی'],r['طول جغرافیایی']].filter(Boolean).join(' , ');
  const sig=r['امضاء روزانه راننده']?'<img id="fix510Signature" src="'+r['امضاء روزانه راننده']+'" style="max-width:230px;max-height:90px;object-fit:contain">':'ثبت نشده';
  root.innerHTML='<div class="page fix510-preview-page"><button class="back" type="button" id="fix510Back">بازگشت به فرم</button><h2 style="text-align:center">پیش‌نمایش کارکرد راننده</h2><article id="fix510Preview" dir="rtl" style="background:white;color:#17252d;padding:18px;border:1px solid #bbc5ca;border-radius:8px;font-family:Tahoma;line-height:1.8"><header style="text-align:center;background:#173d53;color:white;padding:14px"><h2>گروه صنعتی و معدنی گوهر زمین ایران</h2>پیش‌نمایش ثبت کارکرد روزانه راننده</header><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0">'+fields.map(([k,v])=>'<div style="border:1px solid #ccd4d8;padding:7px"><b>'+esc(k)+':</b> '+esc(v)+'</div>').join('')+'</div>'+(gps?'<p><b>مختصات جغرافیایی:</b> '+esc(gps)+'</p>':'')+'<p><b>امضای روزانه راننده:</b><br>'+sig+'</p><p style="text-align:center">امضای مسئول ثبت: ............................</p></article><div class="list" style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap"><button id="fix510Jpg" type="button">ذخیره عکس JPG</button><button id="fix510Final" class="save" type="button">ذخیره نهایی کارکرد</button></div><p style="text-align:center">ثبت در سوابق فقط پس از زدن «ذخیره نهایی کارکرد» انجام می‌شود.</p></div>';
  document.getElementById('fix510Back').onclick=()=>{root.innerHTML=formHtml;window.refreshWorkForm();restore(r)};
  document.getElementById('fix510Jpg').onclick=saveJpg;
  document.getElementById('fix510Final').onclick=finalSave;
 }
 function restore(r){
  const f=document.getElementById('workForm');if(!f)return;
  const d=document.getElementById('workDriver');if(d){d.value=r['نام راننده']||'';d.dispatchEvent(new Event('change'))}
  for(const [k,v] of Object.entries(r)){const el=f.elements.namedItem(k);if(el&&el.type!=='file'&&el.type!=='checkbox')el.value=v??''}
  for(const [id,key] of [['applyBreakfastDeduction','کسر صبحانه اعمال شود'],['applyLunchDeduction','کسر ناهار اعمال شود']]){const el=document.getElementById(id);if(el)el.checked=r[key]==='بله'}
  const sig=document.getElementById('dailyDriverSignatureData');if(sig)sig.value=r['امضاء روزانه راننده']||'';
  const c=document.getElementById('dailyDriverSignature');if(c&&sig?.value){const im=new Image();im.onload=()=>c.getContext('2d').drawImage(im,0,0,c.width,c.height);im.src=sig.value}
 }
 async function saveJpg(){
  const r=pending,article=document.getElementById('fix510Preview');if(!r||!article)return;
  const entries=Object.entries(r).filter(([k,v])=>!k.startsWith('_')&&k!=='امضاء روزانه راننده'&&v!==''&&v!=null&&!k.includes('اعمال شود'));
  const W=1400,H=Math.max(850,330+entries.length*54),c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');if(!x){toast('ساخت تصویر ممکن نشد');return}
  x.fillStyle='#fff';x.fillRect(0,0,W,H);x.fillStyle='#173d53';x.fillRect(0,0,W,165);x.direction='rtl';x.textAlign='center';x.fillStyle='#fff';x.font='bold 38px Tahoma';x.fillText('گروه صنعتی و معدنی گوهر زمین ایران',W/2,65);x.font='bold 30px Tahoma';x.fillText('پیش‌نمایش ثبت کارکرد روزانه راننده',W/2,120);
  x.textAlign='right';x.fillStyle='#17252d';x.font='25px Tahoma';let y=230;for(const [k,v] of entries){x.fillText(k+' : '+String(v),W-65,y);y+=54}
  if(r['مختصات GPS']||r['عرض جغرافیایی']||r['طول جغرافیایی']){x.fillText('مختصات جغرافیایی: '+(r['مختصات GPS']||[r['عرض جغرافیایی'],r['طول جغرافیایی']].filter(Boolean).join(' , ')),W-65,y);y+=60}
  if(r['امضاء روزانه راننده']){try{const im=new Image();await new Promise((resolve,reject)=>{im.onload=resolve;im.onerror=reject;im.src=r['امضاء روزانه راننده']});x.fillText('امضای روزانه راننده:',W-65,y);x.drawImage(im,W-360,y+20,280,75);y+=115}catch(e){console.warn('signature image skipped',e)}}
  const data=c.toDataURL('image/jpeg',.92).split(',')[1],name='کارکرد-'+String(r['نام راننده']||'راننده').replace(/[\\/:*?"<>|]/g,'-')+'-'+Date.now()+'.jpg';
  try{if(window.MinePrint?.saveJpg){window.MinePrint.saveJpg(data,name);toast('درخواست ذخیره عکس JPG ارسال شد')}else{const a=document.createElement('a');a.href='data:image/jpeg;base64,'+data;a.download=name;document.body.appendChild(a);a.click();a.remove();toast('عکس JPG آماده ذخیره شد')}}catch(e){console.error(e);toast('ذخیره عکس انجام نشد: '+e.message)}
 }
 function finalSave(){
  if(!pending)return;
  try{const rows=window.load('records:کارکرد راننده‌ها');if(!Array.isArray(rows))throw Error('فهرست سوابق معتبر نیست');rows.unshift({...pending,_date:new Date().toLocaleString('fa-IR',{timeZone:'Asia/Tehran'})});localStorage.setItem('records:کارکرد راننده‌ها',JSON.stringify(rows));pending=null;toast('کارکرد با موفقیت در سوابق ثبت شد');window.driverWorkPage()}
  catch(e){console.error('FIX510 final save',e);toast('ذخیره نهایی ناموفق بود: '+(e.message||'خطای ذخیره‌سازی'))}
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',install,{once:true});else install();
 // FIX511: capture the actual form submission before any legacy DOM0 onsubmit handler.
 // This is intentionally independent of refreshWorkForm wrapping, which was not reliable.
 document.addEventListener('submit',function(e){
  const form=e.target;
  if(!form||form.id!=='workForm')return;
  e.preventDefault();e.stopImmediatePropagation();
  const btn=form.querySelector('button.save');
  if(btn){btn.disabled=true;btn.textContent='در حال آماده‌سازی پیش‌نمایش...'}
  (async()=>{
   try{
    const r=typeof window.fileInputsToData==='function'?await window.fileInputsToData(form):Object.fromEntries(new FormData(form));
    r['امضاء روزانه راننده']=document.getElementById('dailyDriverSignatureData')?.value||r['امضاء روزانه راننده']||'';
    const unit=String(r['نوع توافق']||'');
    const mins=typeof window.driverWorkMinutes==='function'?window.driverWorkMinutes(r):0;
    const rate=typeof window.driverNumeric==='function'?window.driverNumeric(r['مبلغ قرارداد']):Number(r['مبلغ قرارداد']||0);
    if(!r['نام راننده'])throw Error('ابتدا راننده را انتخاب کنید');
    if(unit.includes('ساعتی')&&rate<=0)throw Error('مبلغ قرارداد معتبر نیست');
    if(unit.includes('ساعتی')&&mins<=0&&!String(r['مرخصی']||'').trim())throw Error('ساعت شروع و پایان را بررسی کنید');
    r['کارکرد خالص (دقیقه)']=mins;
    r['کارکرد خالص']=Math.floor(mins/60)+' ساعت و '+mins%60+' دقیقه';
    r['مبلغ کارکرد برآوردی']=unit.includes('ساعتی')?Math.round(mins/60*rate):(typeof window.driverNumeric==='function'?window.driverNumeric(r['مبلغ کارکرد برآوردی']):Number(r['مبلغ کارکرد برآوردی']||0));
    r['کسر صبحانه اعمال شود']=document.getElementById('breakfastDeductionValue')?.value||'خیر';
    r['کسر ناهار اعمال شود']=document.getElementById('lunchDeductionValue')?.value||'خیر';
    const root=document.getElementById('view');if(!root)throw Error('صفحه اصلی نمایش برنامه پیدا نشد');
    pending=r;formHtml=root.innerHTML;showPreview();
   }catch(err){console.error('FIX511 submit interception',err);toast(err.message||'آماده‌سازی پیش‌نمایش ناموفق بود')}
   finally{if(btn&&btn.isConnected){btn.disabled=false;btn.textContent='ذخیره کارکرد'}}
  })();
 },true);
})();
"""
for p in [ROOT/'patches.js',ROOT/'WEB_VERSION/patches.js',ROOT/'app/src/main/assets/www/patches.js']:
    if not p.exists(): raise SystemExit(f'missing runtime: {p}')
    s=p.read_text(encoding='utf-8')
    marker='/* FIX509: dedicated driver-work preview; JPG export; explicit final save. */'
    marker510='/* FIX510: isolated driver-work preview; resolve view root explicitly; cache bust. */'
    marker511='/* FIX511: capture the real active workForm submit before legacy handlers. */'
    for old in (marker,marker510,marker511):
        if old in s:s=s.split(old,1)[0].rstrip()
    if marker in s:s=s.split(marker,1)[0].rstrip()
    if '/* FIX511: capture the real active workForm submit before legacy handlers. */' not in s:p.write_text(s+'\n'+PATCH+'\n',encoding='utf-8')
# Force Android WebView to fetch the changed runtime instead of a cached patches.js?v=496.
for p in [ROOT/'persist.js',ROOT/'WEB_VERSION/persist.js',ROOT/'app/src/main/assets/www/persist.js']:
    if p.exists():
        s=p.read_text(encoding='utf-8')
        s=s.replace('app.js?v=496','app.js?v=511').replace('patches.js?v=496','patches.js?v=511')
        p.write_text(s,encoding='utf-8')
print('FIX511 applied: capture-phase submit interception on the active work form, independent preview, and cache bust.')
