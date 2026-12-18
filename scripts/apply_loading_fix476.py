from pathlib import Path
import hashlib
root=Path('.')
mirrors=[root/'app.js',root/'WEB_VERSION/app.js',root/'app/src/main/assets/www/app.js']
css_old='      </style><div class="lp-question">پیش‌نمایش برگه بارگیری'
css_new='''      /* FIX476: final override after legacy responsive rules; enlarge only the Iran code. */
      #loadingA4Confirm .lp-p4{font-size:clamp(20px,4.2vw,31px)!important;font-weight:900!important;line-height:1!important;letter-spacing:0!important}
      @media print{#loadingA4Confirm .lp-p4{font-size:16pt!important;font-weight:900!important}}
      </style><div class="lp-question">پیش‌نمایش برگه بارگیری'''
js_old="""    overlay.querySelector('.lp-back').onclick=()=>overlay.remove();
    overlay.querySelector('.lp-save').onclick=()=>{overlay.remove();onSave();};
  }
"""
js_new="""    overlay.querySelector('.lp-back').onclick=()=>overlay.remove();
    overlay.querySelector('.lp-save').onclick=()=>{
      const button=overlay.querySelector('.lp-save');
      if(!window.MinePrint||typeof window.MinePrint.saveHtmlAsJpg!=='function'){appToast('ذخیره مستقیم تصویر در گالری فقط در نسخه نصب‌شده برنامه پشتیبانی می‌شود');return}
      button.disabled=true;button.textContent='در حال ذخیره تصویر در گالری…';
      const copy=overlay.cloneNode(true);copy.querySelector('.lp-question')?.remove();copy.querySelector('.lp-toolbar')?.remove();
      copy.style.cssText='position:static!important;inset:auto!important;display:block!important;overflow:visible!important;background:#fff!important;width:794px!important;min-height:0!important;padding:0!important;margin:0!important';
      const wrap=copy.querySelector('.lp-wrap');if(wrap)wrap.style.cssText='width:794px!important;max-width:794px!important;margin:0!important;padding:0!important;background:#fff!important';
      const sheet=copy.querySelector('.lp-sheet');if(sheet)sheet.style.cssText+='width:794px!important;min-height:0!important;height:auto!important;max-height:none!important;overflow:visible!important;margin:0!important';
      const html='<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=1240,initial-scale=1"><title>گزارش بارگیری</title></head><body style="margin:0;padding:0;background:#fff">'+copy.outerHTML+'</body></html>';
      const clean=s=>String(s||'').replace(/[\\\\/:*?"<>|]/g,'-').replace(/\\s+/g,'-').slice(0,70);
      const filename='بارگیری-پیش‌نمایش-'+new Date().toISOString().replace(/[:.]/g,'-')+'.jpg';
      const requestId='loading-preview-'+Date.now()+'-'+Math.random().toString(36).slice(2,8);
      window._loadingPreviewSaveRequests=window._loadingPreviewSaveRequests||{};window._loadingPreviewSaveRequests[requestId]={overlay,onSave,button};
      try{window.MinePrint.saveHtmlAsJpg(html,filename,requestId)}catch(e){delete window._loadingPreviewSaveRequests[requestId];button.disabled=false;button.textContent='بله، ذخیره نهایی';appToast('ارسال تصویر برای ذخیره ناموفق بود');console.error(e)}
    };
  }
  window.onLoadingPreviewImageSaved=function(requestId,success,message){
    const pending=window._loadingPreviewSaveRequests&&window._loadingPreviewSaveRequests[requestId];if(!pending)return;delete window._loadingPreviewSaveRequests[requestId];
    if(success){pending.overlay.remove();appToast(message||'عکس پیش‌نمایش در گالری ذخیره شد');pending.onSave()}
    else{pending.button.disabled=false;pending.button.textContent='بله، ذخیره نهایی';appToast(message||'ذخیره عکس ناموفق بود؛ اطلاعات هنوز ثبت نشده است')}
  };
"""
for p in mirrors:
 s=p.read_text(encoding='utf-8')
 if 'FIX476: final override' not in s:
  if s.count(css_old)!=1: raise SystemExit(f'{p}: CSS anchor count {s.count(css_old)}')
  s=s.replace(css_old,css_new,1)
 if 'window.onLoadingPreviewImageSaved=function' not in s:
  if s.count(js_old)!=1: raise SystemExit(f'{p}: preview save anchor count {s.count(js_old)}')
  s=s.replace(js_old,js_new,1)
 p.write_text(s,encoding='utf-8')
java=root/'app/src/main/java/ir/minemanagement/app/MainActivity.java'
s=java.read_text(encoding='utf-8')
if 'saveHtmlAsJpg(String html' not in s:
 anchor='    @JavascriptInterface public void saveText(String text,String filename){'
 if s.count(anchor)!=1: raise SystemExit('Java saveText anchor missing/ambiguous')
 method=r'''    @JavascriptInterface public void saveHtmlAsJpg(String html,String filename,String requestId){
      activity.runOnUiThread(()->{
        final WebView shot=new WebView(activity);
        final android.view.ViewGroup decor=(android.view.ViewGroup)activity.getWindow().getDecorView();
        final boolean[] finished={false};
        final Runnable cleanup=()->{
          try{if(shot.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)shot.getParent()).removeView(shot);}catch(Exception ignored){}
          try{shot.stopLoading();shot.destroy();}catch(Exception ignored){}
        };
        final java.util.function.BiConsumer<Boolean,String> result=(ok,msg)->{
          try{if(web!=null)web.evaluateJavascript("window.onLoadingPreviewImageSaved&&window.onLoadingPreviewImageSaved("+org.json.JSONObject.quote(requestId)+","+ok+","+org.json.JSONObject.quote(msg)+")",null);}catch(Exception ignored){}
        };
        try{
          if(html==null||html.trim().isEmpty())throw new Exception("empty-html");
          shot.getSettings().setJavaScriptEnabled(false);
          shot.getSettings().setDomStorageEnabled(false);
          shot.getSettings().setAllowFileAccess(true);
          shot.setBackgroundColor(android.graphics.Color.WHITE);
          shot.setLayerType(View.LAYER_TYPE_SOFTWARE,null);
          shot.setAlpha(0.01f);
          decor.addView(shot,0,new android.widget.FrameLayout.LayoutParams(1240,android.view.ViewGroup.LayoutParams.WRAP_CONTENT,android.view.Gravity.TOP|android.view.Gravity.START));
          shot.setWebViewClient(new WebViewClient(){
            @Override public void onPageFinished(WebView v,String url){
              if(finished[0])return;
              finished[0]=true;
              v.postDelayed(()->{
                try{
                  v.measure(View.MeasureSpec.makeMeasureSpec(1240,View.MeasureSpec.EXACTLY),View.MeasureSpec.makeMeasureSpec(0,View.MeasureSpec.UNSPECIFIED));
                  int h=(int)Math.ceil(v.getContentHeight()*v.getScale());
                  if(h<=0||h>10000)throw new Exception("invalid-image-height:"+h);
                  v.layout(0,0,1240,h);
                  android.graphics.Bitmap bitmap=android.graphics.Bitmap.createBitmap(1240,h,android.graphics.Bitmap.Config.ARGB_8888);
                  android.graphics.Canvas canvas=new android.graphics.Canvas(bitmap);
                  canvas.drawColor(android.graphics.Color.WHITE);
                  v.draw(canvas);
                  java.io.ByteArrayOutputStream bytes=new java.io.ByteArrayOutputStream();
                  if(!bitmap.compress(android.graphics.Bitmap.CompressFormat.JPEG,94,bytes))throw new Exception("jpeg-encode-failed");
                  bitmap.recycle();
                  String raw=(filename==null||filename.trim().isEmpty()?"گزارش-بارگیری.jpg":filename.trim());
                  StringBuilder name=new StringBuilder();
                  for(int i=0;i<raw.length();i++){
                    char ch=raw.charAt(i);
                    name.append((ch=='/'||ch=='\\'||ch==':'||ch=='*'||ch=='?'||ch=='"'||ch=='<'||ch=='>'||ch=='|')?'-':ch);
                  }
                  String safe=name.toString();
                  if(!safe.toLowerCase(java.util.Locale.ROOT).endsWith(".jpg"))safe+=".jpg";
                  android.content.ContentValues values=new android.content.ContentValues();
                  values.put(android.provider.MediaStore.Images.Media.DISPLAY_NAME,safe);
                  values.put(android.provider.MediaStore.Images.Media.MIME_TYPE,"image/jpeg");
                  values.put(android.provider.MediaStore.Images.Media.RELATIVE_PATH,android.os.Environment.DIRECTORY_PICTURES+"/modiriat.madan");
                  values.put(android.provider.MediaStore.Images.Media.IS_PENDING,1);
                  android.net.Uri uri=activity.getContentResolver().insert(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI,values);
                  if(uri==null)throw new Exception("media-insert-failed");
                  try(java.io.OutputStream out=activity.getContentResolver().openOutputStream(uri,"w")){
                    if(out==null)throw new Exception("media-stream-failed");
                    bytes.writeTo(out);
                    out.flush();
                  }
                  android.content.ContentValues done=new android.content.ContentValues();
                  done.put(android.provider.MediaStore.Images.Media.IS_PENDING,0);
                  if(activity.getContentResolver().update(uri,done,null,null)<=0)throw new Exception("media-publish-failed");
                  result.accept(true,"تصویر پیش‌نمایش در گالری، پوشه Pictures/modiriat.madan ذخیره شد");
                  android.widget.Toast.makeText(activity,"تصویر پیش‌نمایش در گالری ذخیره شد",android.widget.Toast.LENGTH_LONG).show();
                }catch(Exception e){
                  android.util.Log.e("MinePrint","saveHtmlAsJpg failed",e);
                  result.accept(false,"ذخیره عکس پیش‌نمایش ناموفق بود؛ اطلاعات بارگیری ثبت نشد");
                  android.widget.Toast.makeText(activity,"ذخیره عکس پیش‌نمایش ناموفق بود",android.widget.Toast.LENGTH_LONG).show();
                }finally{
                  cleanup.run();
                }
              },650);
            }
          });
          shot.loadDataWithBaseURL("file:///android_asset/www/",html,"text/html","UTF-8",null);
        }catch(Exception e){
          android.util.Log.e("MinePrint","saveHtmlAsJpg setup failed",e);
          result.accept(false,"آماده‌سازی عکس پیش‌نمایش ناموفق بود");
          cleanup.run();
        }
      });
    }
'''
 s=s.replace(anchor,method+anchor,1);java.write_text(s,encoding='utf-8')
if len({hashlib.sha256((root/n).read_bytes()).hexdigest() for n in ['app.js','WEB_VERSION/app.js','app/src/main/assets/www/app.js']})!=1: raise SystemExit('runtime mirrors diverged')
print('FIX476 applied')
