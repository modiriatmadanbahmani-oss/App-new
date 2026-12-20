from pathlib import Path
import re, hashlib, shutil

ROOT=Path(".")
asset=ROOT/"app/src/main/assets/www"
app=asset/"app.js"
patch=asset/"patches.js"
java=ROOT/"app/src/main/java/ir/minemanagement/app/MainActivity.java"
for p in (app,patch,java):
    if not p.is_file(): raise SystemExit("FIX518 missing source: "+str(p))
a=app.read_text(encoding="utf-8")
p=patch.read_text(encoding="utf-8")
j=java.read_text(encoding="utf-8")
for marker in ("function driverWorkDetail(","function driverWorkRecordExport(","function driverWorkPage()","window.driverWorkRecordsPage"):
    if marker not in a+p: raise SystemExit("FIX518 audit failed: missing "+marker)
if "captureElementJpg(double left" not in j or "saveJpgWithCallback" not in j or "notifyJpgSaveResult" not in j:
    raise SystemExit("FIX518 audit failed: Android JPG bridge incomplete")
# FIX501 already established that WebView.getScale() converts CSS pixels to native
# view pixels. Multiplying display density again double-scales the crop and makes
# the requested preview rectangle exceed the WebView bitmap on high-density phones.
old_scale="float scale=activity.getResources().getDisplayMetrics().density*target.getScale();"
new_scale="float scale=target.getScale();"
if old_scale in j:
    j=j.replace(old_scale,new_scale,1)
elif new_scale not in j:
    raise SystemExit("FIX518: native capture scale expression is unexpected")
java.write_text(j,encoding="utf-8")
if new_scale not in j or old_scale in j:
    raise SystemExit("FIX518 audit failed: WebView capture scale is not FIX501-compatible")

PATCH=r"""
/* FIX518: repair driver JPG exports, amount formatting, detail-page cleanup and Android Back routing. */
(function fix518DriverWorkEndToEnd(){
 if(window.__FIX518_DRIVER_WORK__)return;
 window.__FIX518_DRIVER_WORK__=true;
 const fa=v=>String(v??'').replace(/[0-9]/g,d=>'۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
 const en=v=>String(v??'').replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d));
 const view=()=>document.getElementById('view');
 const clean=v=>String(v??'').replace(/\s+/g,' ').trim();
 const toMoney=v=>{
  let s=en(v).replace(/[٬,،\s]/g,'').replace(/[^0-9.-]/g,'');
  if(!s)return '';
  const parts=s.split('.');
  parts[0]=parts[0].replace(/\B(?=(\d{3})+(?!\d))/g,'٬');
  return fa(parts.join('.'));
 };
 function formatRate(){
  const el=document.getElementById('workContractAmount');
  if(!el)return;
  const suffix=/تومان/.test(el.value)?' تومان':'';
  el.value=toMoney(el.value)+suffix;
  el.lang='fa';el.dir='rtl';
 }
 function persianizePage(){
  const root=view();if(!root)return;
  const page=root.querySelector('.page');if(!page)return;
  const heading=clean(page.querySelector('h2')?.textContent||'');
  const driverScreen=!!page.querySelector('#workForm,#fix512FolderList,.driverWorkFoldersPage') ||
    /^📁/.test(heading) || /سوابق کارکرد/.test(page.innerText||'') ||
    /کارکرد راننده|جزئیات کارکرد|ریز کارکرد/.test(heading) ||
    page.classList.contains('driverWorkFoldersPage');
  if(!driverScreen)return;
  if(/جزئیات کارکرد/.test(heading)){
   page.classList.add('fix518DriverDetailPage');
   page.querySelectorAll('hr').forEach(x=>x.remove());
   page.style.setProperty('border-bottom','0','important');
   page.style.setProperty('box-shadow','none','important');
  }
  const walker=document.createTreeWalker(page,NodeFilter.SHOW_TEXT);
  const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
  nodes.forEach(n=>{if(n.nodeValue&&/[0-9]/.test(n.nodeValue))n.nodeValue=fa(n.nodeValue)});
  page.querySelectorAll('input:not([type=time]):not([type=file]),textarea,output').forEach(el=>{
   if(el.id==='workContractAmount'){formatRate();return;}
   const label=clean(el.closest('label')?.textContent||el.parentElement?.textContent||'');
   const key=String(el.name||'')+' '+String(el.id||'')+' '+label;
   if(/مبلغ|نرخ|تومان/.test(key)&&el.value)el.value=toMoney(el.value);
   else if(el.value&&/[0-9]/.test(el.value))el.value=fa(el.value);
  });
 }
 // The contract amount is populated by the existing inline onchange handler. Format it
 // after that handler has assigned the selected contract value, not before it.
 document.addEventListener('change',e=>{
  if(e.target?.id==='workDriver')setTimeout(()=>{formatRate();persianizePage()},0);
 },false);
 const observerRoot=view();
 if(observerRoot&&!observerRoot.dataset.fix518Observer){
  observerRoot.dataset.fix518Observer='1';
  new MutationObserver(()=>setTimeout(persianizePage,0)).observe(observerRoot,{childList:true,subtree:true,characterData:true});
 }
 document.addEventListener('DOMContentLoaded',persianizePage,{once:true});
 setTimeout(persianizePage,0);

 // Keep a real snapshot of the page from which the user opened a driver's detail.
 let previous=null;
 function savePrevious(){
  const root=view();if(!root)return;
  const page=root.querySelector('.page');
  previous={html:root.innerHTML,scrollTop:page?.scrollTop||0,windowY:window.scrollY||0};
 }
 function isDetail(){
  const root=view();if(!root)return false;
  const h=clean(root.querySelector('.page h2')?.textContent||'');
  return !!previous && (/جزئیات کارکرد/.test(h)||root.querySelector('.fix518DriverDetailPage'));
 }
 function restorePrevious(){
  const root=view();if(!root||!previous)return false;
  const saved=previous;previous=null;
  root.innerHTML=saved.html;
  const page=root.querySelector('.page');
  if(page)page.scrollTop=saved.scrollTop;
  window.scrollTo(0,saved.windowY);
  persianizePage();
  return true;
 }
 window.fix518ReturnToDriverPreviousPage=restorePrevious;
 // Capture before the inline onclick replaces #view.
 document.addEventListener('click',e=>{
  const el=e.target?.closest?.('button,a,[role=button]');
  if(!el)return;
  const label=clean(el.innerText||el.textContent||'');
  if(/^(جزئیات|مشاهده جزئیات|نمایش جزئیات)$/.test(label)){
   savePrevious();
   setTimeout(persianizePage,0);
   return;
  }
  if(isDetail() && el.matches('.page button.back,.page [data-mine-back]')){
   e.preventDefault();e.stopImmediatePropagation();restorePrevious();
  }
 },true);
 // The Android bridge calls mineHandleSystemBack directly. Handle the driver detail
 // before the app-wide route stack can click its generic Back button (which jumps to menu).
 const priorBack=window.mineHandleSystemBack;
 const driverBack=function(){
  if(isDetail()){restorePrevious();return true;}
  return typeof priorBack==='function'?priorBack.apply(this,arguments):true;
 };
 window.mineHandleSystemBack=driverBack;
 window.mineRouteStackBack=driverBack;
 window.mineBackController=window.mineBackController||{};
 window.mineBackController.back=driverBack;
 window.addEventListener('popstate',()=>{if(isDetail())restorePrevious()});

 // Detail-page JPG previously used <a download>, which does not reliably save into Android
 // WebView's Gallery. Render the same report to JPEG and send its bytes through MediaStore.
 const oldExport=window.driverWorkRecordExport;
 window.driverWorkRecordExport=async function(index,format){
  if(format!=='jpg')return typeof oldExport==='function'?oldExport.apply(this,arguments):undefined;
  const records=window.load?.('records:کارکرد راننده‌ها')||[];
  const r=records[index];if(!r){window.appToast?.('سابقه کارکرد پیدا نشد');return;}
  if(!window.MinePrint||typeof window.MinePrint.saveJpgWithCallback!=='function'){
   window.appToast?.('ارتباط ذخیره عکس با گالری اندروید برقرار نیست');return;
  }
  try{
   const fields=typeof window.driverWorkReportRows==='function'?window.driverWorkReportRows(r):
    Object.entries(r).filter(([k,v])=>!k.startsWith('_')&&v!==''&&v!=null&&k!=='امضاء روزانه راننده');
   const date=String(r['تاریخ']||r._date||'');
   const lines=[];
   const wrap=(ctx,text,max)=>{
    const words=String(text??'').split(/\s+/);let line='';
    for(const word of words){
     const candidate=line?line+' '+word:word;
     if(line&&ctx.measureText(candidate).width>max){lines.push(line);line=word;}else line=candidate;
    }
    if(line)lines.push(line);
   };
   const measure=document.createElement('canvas').getContext('2d');
   if(!measure)throw new Error('ساخت تصویر گزارش ممکن نشد');
   measure.font='25px Tahoma';
   wrap(measure,'تاریخ: '+fa(date),1080);
   for(const [k,v] of fields)wrap(measure,fa(k+': '+String(v??'')),1080);
   const sig=r['امضاء روزانه راننده']||'';
   const H=Math.max(1754,250+lines.length*48+(sig?180:90));
   if(H>30000)throw new Error('حجم گزارش برای ساخت عکس بیش از حد مجاز است');
   const canvas=document.createElement('canvas');canvas.width=1240;canvas.height=H;
   const ctx=canvas.getContext('2d');if(!ctx)throw new Error('ساخت بوم تصویر ممکن نشد');
   ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,H);
   ctx.fillStyle='#173d53';ctx.fillRect(0,0,1240,150);
   ctx.fillStyle='#fff';ctx.direction='rtl';ctx.textAlign='center';ctx.font='bold 34px Tahoma';
   ctx.fillText('گروه صنعتی و معدنی گوهر زمین ایران',620,55);
   ctx.font='bold 29px Tahoma';ctx.fillText('گزارش جزئیات کارکرد روزانه راننده',620,108);
   ctx.fillStyle='#17252d';ctx.textAlign='right';ctx.font='25px Tahoma';
   let y=215;for(const line of lines){ctx.fillText(line,1170,y);y+=48;}
   if(sig){
    try{
     const img=new Image();
     await new Promise((resolve,reject)=>{img.onload=resolve;img.onerror=()=>reject(new Error('بارگذاری امضای راننده ناموفق بود'));img.src=sig});
     ctx.strokeStyle='#888';ctx.strokeRect(75,y+8,280,130);ctx.drawImage(img,82,y+14,266,118);
     ctx.fillStyle='#17252d';ctx.fillText('امضای روزانه راننده',1170,y+45);
    }catch(err){console.warn('FIX518 signature image',err)}
   }else{ctx.fillStyle='#17252d';ctx.fillText('امضای روزانه راننده: ثبت نشده',1170,y+40)}
   const data=canvas.toDataURL('image/jpeg',0.94);
   const base64=data.substring(data.indexOf(',')+1);
   if(!base64||base64.length<100)throw new Error('تصویر گزارش خالی است');
   const requestId='driver-detail-jpg-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
   const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
   const saved=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('پاسخ گالری اندروید دریافت نشد'))},45000);
    waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];ok?resolve(true):reject(new Error('ذخیره عکس در گالری ناموفق بود'))};
    try{
     const filename='جزئیات-کارکرد-'+String(r['نام راننده']||'راننده').replace(/[\\/:*?"<>|]/g,'-')+'-'+Date.now()+'.jpg';
     window.MinePrint.saveJpgWithCallback(base64,filename,requestId);
    }catch(err){clearTimeout(timer);delete waiters[requestId];reject(err)}
   });
   if(saved)window.appToast?.('عکس جزئیات کارکرد در گالری / Pictures/modiriat.madan ذخیره شد');
  }catch(err){console.error('FIX518 driver detail JPG',err);window.appToast?.('ذخیره عکس جزئیات ناموفق بود: '+(err?.message||'خطای نامشخص'))}
 };
 // Remove the stale bottom rule/pseudo decoration only from the detail page.
 const style=document.createElement('style');
 style.textContent='#view .fix518DriverDetailPage{border:0!important;box-shadow:none!important;background-clip:padding-box!important}#view .fix518DriverDetailPage::before,#view .fix518DriverDetailPage::after{content:none!important;display:none!important;border:0!important;box-shadow:none!important}#view .fix518DriverDetailPage hr{display:none!important}';
 document.head.appendChild(style);
})();
"""
if "FIX518: repair driver JPG exports" not in p:
    p += "\n"+PATCH+"\n"
patch.write_text(p,encoding="utf-8")
# The release packages three byte-identical runtime copies; publish the patched canonical file to both mirrors.
shutil.copyfile(patch,ROOT/"patches.js")
shutil.copyfile(patch,ROOT/"WEB_VERSION/patches.js")
# Persist cache bust so the Android WebView cannot keep the FIX517 patches.js.
for base in (ROOT/"persist.js",ROOT/"WEB_VERSION/persist.js",asset/"persist.js"):
    if not base.is_file(): raise SystemExit("FIX518 missing persist.js: "+str(base))
    s=base.read_text(encoding="utf-8")
    s=re.sub(r"(patches\.js\?v=)\d+",r"\g<1>518",s)
    base.write_text(s,encoding="utf-8")
# Keep the three delivered runtime copies byte-identical.
for name in ("app.js","patches.js","persist.js","index.html","style.css","sw.js"):
    copies=[ROOT/name,ROOT/"WEB_VERSION"/name,asset/name]
    if any(not x.is_file() for x in copies): raise SystemExit("FIX518 missing runtime mirror: "+name)
    if len({hashlib.sha256(x.read_bytes()).hexdigest() for x in copies})!=1:
        raise SystemExit("FIX518 runtime mirrors differ: "+name)
# Static audit of all driver menu destinations and Android bridge calls.
required=("driverWorkMenuPage","driverWorkRegistrationPage","driverWorkRecordsPage","driverWorkReportsMenuPage","driverWorkReportsPage","driverAccountsPage","driverAccountDetail","driverWorkRecordExport","openDriverWorkFolder")
for symbol in required:
    if symbol not in a+p: raise SystemExit("FIX518 driver menu audit missing: "+symbol)
if "MinePrint.saveJpgWithCallback(base64,filename,requestId)" not in p:
    raise SystemExit("FIX518 detail JPG is not connected to Android MediaStore")
if "window.mineHandleSystemBack=driverBack" not in p:
    raise SystemExit("FIX518 Android Back route missing")
print("FIX518 OK: Android MediaStore JPG route for detail exports; Persian driver contract amount and detail digits; detail-page Android Back restores prior folder/list; stale green detail-page decoration removed; driver menu source audit and runtime mirrors passed.")
