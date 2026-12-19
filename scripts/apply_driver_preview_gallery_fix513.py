from pathlib import Path
# Trigger release build after adding the FIX513 workflow step.
import re

p=Path("app/src/main/java/ir/minemanagement/app/MainActivity.java")
if not p.is_file(): raise SystemExit("FIX513: MainActivity.java missing")
s=p.read_text(encoding="utf-8")

# Enable full-document WebView drawing before creating the WebView.
needle="    web=new WebView(this); web.clearCache(true); setContentView(web);"
replacement="    WebView.enableSlowWholeDocumentDraw();\n    web=new WebView(this); web.clearCache(true); setContentView(web);"
if "WebView.enableSlowWholeDocumentDraw();" not in s:
    if needle not in s: raise SystemExit("FIX513: WebView creation anchor missing")
    s=s.replace(needle,replacement,1)

# Capture the real WebView drawing, including content taller than the phone viewport.
start=s.find("    @JavascriptInterface public void captureElementJpg(")
end=s.find("\n    @JavascriptInterface public void saveJpg(",start)
if start<0 or end<0: raise SystemExit("FIX513: native preview capture method not found")
method=r'''    @JavascriptInterface public void captureElementJpg(double left,double top,double width,double height,String filename,String requestId){
      activity.runOnUiThread(()->{
        android.graphics.Bitmap crop=null;
        try{
          MainActivity host=(MainActivity)activity;
          WebView target=host.web;
          if(target==null||target.getWidth()<=0||target.getHeight()<=0)throw new Exception("صفحه پیش‌نمایش آماده عکس‌برداری نیست");
          target.invalidate();
          target.buildDrawingCache(false);
          android.graphics.Picture picture=target.capturePicture();
          if(picture==null||picture.getWidth()<=0||picture.getHeight()<=0)throw new Exception("تصویر کامل پیش‌نمایش از وب‌ویو دریافت نشد");
          float scale=target.getScale();
          int x=(int)Math.floor(target.getScrollX()+left*scale);
          int y=(int)Math.floor(target.getScrollY()+top*scale);
          int w=(int)Math.ceil(width*scale);
          int h=(int)Math.ceil(height*scale);
          if(w<=0||h<=0)throw new Exception("ابعاد پیش‌نمایش معتبر نیست");
          if(x<0||y<0||x+w>picture.getWidth()||y+h>picture.getHeight())
            throw new Exception("ابعاد پیش‌نمایش خارج از تصویر کامل وب‌ویو است ("+x+","+y+","+w+","+h+" / "+picture.getWidth()+"x"+picture.getHeight()+")");
          crop=android.graphics.Bitmap.createBitmap(w,h,android.graphics.Bitmap.Config.ARGB_8888);
          android.graphics.Canvas canvas=new android.graphics.Canvas(crop);
          canvas.drawColor(android.graphics.Color.WHITE);
          canvas.translate(-x,-y);
          picture.draw(canvas);
          java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
          if(!crop.compress(android.graphics.Bitmap.CompressFormat.JPEG,96,out))throw new Exception("تبدیل پیش‌نمایش به JPG ناموفق بود");
          String encoded=android.util.Base64.encodeToString(out.toByteArray(),android.util.Base64.NO_WRAP);
          saveJpgInternal(encoded,filename,requestId);
        }catch(Exception e){
          android.util.Log.e("MinePrint","capture full preview element failed",e);
          notifyJpgSaveResult(requestId,false,"عکس‌برداری از پیش‌نمایش ناموفق بود: "+(e.getMessage()==null?"خطای نامشخص":e.getMessage()));
          android.widget.Toast.makeText(activity,"عکس‌برداری از پیش‌نمایش ناموفق بود",android.widget.Toast.LENGTH_LONG).show();
        }finally{
          if(crop!=null&&!crop.isRecycled())crop.recycle();
        }
      });
    }
'''
s=s[:start]+method+s[end:]
p.write_text(s,encoding="utf-8")
print("FIX513 applied: full-document WebView Picture capture replaces viewport-only crop, with scroll-aware coordinates and detailed errors.")
