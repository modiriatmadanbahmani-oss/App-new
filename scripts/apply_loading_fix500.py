#!/usr/bin/env python3
from pathlib import Path
import re, shutil

java = Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
if not java.is_file():
    raise SystemExit("FIX500: MainActivity.java missing")
j = java.read_text(encoding="utf-8")
anchor = '    @JavascriptInterface public void saveJpg(String base64,String filename){saveJpgInternal(base64,filename,null);}'
method = r'''
    @JavascriptInterface public void captureElementJpg(double left,double top,double width,double height,String filename,String requestId){
      activity.runOnUiThread(()->{
        android.graphics.Bitmap whole=null,crop=null;
        try{
          MainActivity host=(MainActivity)activity;
          WebView target=host.web;
          if(target==null||target.getWidth()<=0||target.getHeight()<=0)throw new Exception("صفحه پیش‌نمایش آماده عکس‌برداری نیست");
          float scale=activity.getResources().getDisplayMetrics().density*target.getScale();
          int x=(int)Math.floor(left*scale),y=(int)Math.floor(top*scale);
          int w=(int)Math.ceil(width*scale),h=(int)Math.ceil(height*scale);
          if(w<=0||h<=0)throw new Exception("ابعاد پیش‌نمایش معتبر نیست");
          whole=android.graphics.Bitmap.createBitmap(target.getWidth(),target.getHeight(),android.graphics.Bitmap.Config.ARGB_8888);
          target.draw(new android.graphics.Canvas(whole));
          if(x<0||y<0||x+w>whole.getWidth()||y+h>whole.getHeight())
            throw new Exception("تمام صفحه پیش‌نمایش در قاب گوشی دیده نمی‌شود؛ صفحه را کامل روی نمایشگر قرار دهید");
          crop=android.graphics.Bitmap.createBitmap(whole,x,y,w,h);
          java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
          if(!crop.compress(android.graphics.Bitmap.CompressFormat.JPEG,96,out))throw new Exception("تبدیل پیش‌نمایش به JPG ناموفق بود");
          String encoded=android.util.Base64.encodeToString(out.toByteArray(),android.util.Base64.NO_WRAP);
          saveJpgInternal(encoded,filename,requestId);
        }catch(Exception e){
          android.util.Log.e("MinePrint","capture preview element failed",e);
          notifyJpgSaveResult(requestId,false,"عکس‌برداری از پیش‌نمایش ناموفق بود: "+(e.getMessage()==null?"خطای نامشخص":e.getMessage()));
        }finally{
          if(crop!=null&&!crop.isRecycled())crop.recycle();
          if(whole!=null&&!whole.isRecycled())whole.recycle();
        }
      });
    }
'''
if 'captureElementJpg(double left' not in j:
    if anchor not in j: raise SystemExit("FIX500: native JPG bridge insertion point missing")
    j=j.replace(anchor,method+"\n"+anchor,1)
java.write_text(j,encoding="utf-8")

canonical=Path("app/src/main/assets/www/patches.js")
if not canonical.is_file(): raise SystemExit("FIX500: active patches.js missing")
s=canonical.read_text(encoding="utf-8")
helper = r'''
  // FIX500: capture the actual visible A4 preview element from the Android WebView.
  window.saveExactLoadingPreviewElement=function(sheet,filename,requestId){
    if(!sheet) return Promise.reject(new Error("کادر پیش‌نمایش پیدا نشد"));
    if(!window.MinePrint||typeof window.MinePrint.captureElementJpg!=="function")
      return Promise.reject(new Error("قابلیت عکس‌برداری مستقیم از پیش‌نمایش در اندروید آماده نیست"));
    const rect=sheet.getBoundingClientRect();
    if(rect.width<=0||rect.height<=0) return Promise.reject(new Error("کادر پیش‌نمایش قابل مشاهده نیست"));
    return new Promise((resolve,reject)=>{
      const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
      const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error("پاسخ ذخیره عکس از گوشی دریافت نشد"))},45000);
      waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];ok?resolve(true):reject(new Error("ذخیره عکس پیش‌نمایش ناموفق بود"))};
      try{window.MinePrint.captureElementJpg(rect.left,rect.top,rect.width,rect.height,filename,requestId)}
      catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
    });
  };
'''
if 'window.saveExactLoadingPreviewElement=function' not in s:
    marker='  // FIX483: standalone JPG export button; it never saves or changes the loading record.'
    if marker not in s: raise SystemExit("FIX500: FIX483 handler anchor missing")
    s=s.replace(marker,helper+"\n"+marker,1)

# Replace the independent JPG button's separate Canvas renderer with a native capture of the exact visible sheet.
s=s.replace("""        if(typeof window.makeLoadingPreviewImage!=='function')
          throw new Error('سازنده تصویر پیش‌نمایش در برنامه پیدا نشد');
        const dataUrl=await window.makeLoadingPreviewImage(r);
        const comma=typeof dataUrl==='string'?dataUrl.indexOf(','):-1;
        if(comma<0)throw new Error('ساخت تصویر پیش‌نمایش ناموفق بود');
        const base64=dataUrl.slice(comma+1);
        if(!base64||base64.length<100)throw new Error('تصویر پیش‌نمایش خالی است');
        const requestId='loading-preview-independent-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        const saved=await new Promise((resolve,reject)=>{
          const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
          const timer=setTimeout(()=>{delete waiters[requestId];reject(new Error('پاسخ گوشی برای ذخیره عکس دریافت نشد'))},30000);
          waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];resolve(!!ok)};
          try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId)}
          catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
        });""","""        const sheet=o.querySelector('.f372-sheet');
        if(!sheet)throw new Error('کادر اصلی پیش‌نمایش پیدا نشد');
        const requestId='loading-preview-exact-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
        const saved=await window.saveExactLoadingPreviewElement(sheet,'گزارش-بارگیری-پیش-نمایش-'+Date.now()+'.jpg',requestId);""",1)

# Final-save action also exports the exact visible preview element, not a separately redrawn approximation.
s=s.replace("""    if(typeof window.makeLoadingPreviewImage!=='function')throw Error('سازنده تصویر پیش‌نمایش در برنامه پیدا نشد');
    const dataUrl=await window.makeLoadingPreviewImage(r);
    const comma=typeof dataUrl==='string'?dataUrl.indexOf(','):-1;
    if(comma<0)throw Error('تولید تصویر پیش‌نمایش ناموفق بود');
    const base64=dataUrl.slice(comma+1);
    if(!base64||base64.length<100)throw Error('تصویر پیش‌نمایش خالی است');
    const requestId='fix481-loading-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
    gallerySaved=await new Promise((resolve,reject)=>{
      const waiters=window._mineJpgSaveWaiters||(window._mineJpgSaveWaiters={});
      const timer=setTimeout(()=>{delete waiters[requestId];reject(Error('پاسخ ذخیره‌سازی گالری از گوشی دریافت نشد'))},30000);
      waiters[requestId]=ok=>{clearTimeout(timer);delete waiters[requestId];resolve(!!ok)};
      try{window.MinePrint.saveJpgWithCallback(base64,'گزارش-بارگیری-'+Date.now()+'.jpg',requestId)}
      catch(e){clearTimeout(timer);delete waiters[requestId];reject(e)}
    });""","""    const sheet=o.querySelector('.f372-sheet');
    if(!sheet)throw Error('کادر اصلی پیش‌نمایش پیدا نشد');
    const requestId='fix500-final-loading-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
    gallerySaved=await window.saveExactLoadingPreviewElement(sheet,'گزارش-بارگیری-پیش-نمایش-'+Date.now()+'.jpg',requestId);""",1)

if s.count('window.saveExactLoadingPreviewElement(sheet,')<2:
    raise SystemExit("FIX500: both standalone JPG and final-save paths were not updated")
if "window.MinePrint.captureElementJpg(rect.left,rect.top,rect.width,rect.height,filename,requestId)" not in s:
    raise SystemExit("FIX500: exact WebView element capture bridge is not called")
canonical.write_text(s,encoding="utf-8")
for p in (Path("patches.js"),Path("WEB_VERSION/patches.js")):
    if p.is_file(): shutil.copyfile(canonical,p)
print("FIX500 applied: JPG export now captures the exact visible .f372-sheet from the Android WebView and saves that crop through the existing verified MediaStore callback. Independent JPG and final-save paths updated; runtime patches.js mirrors synchronized.")
