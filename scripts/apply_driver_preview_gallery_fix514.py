from pathlib import Path
import re

root = Path(".")
java = root / "app/src/main/java/ir/minemanagement/app/MainActivity.java"
if not java.is_file():
    raise SystemExit("FIX514: MainActivity.java missing")
s = java.read_text(encoding="utf-8")
start = s.find("    @JavascriptInterface public void captureElementJpg(")
end = s.find("\n    @JavascriptInterface public void saveJpg(", start)
if start < 0 or end < 0:
    raise SystemExit("FIX514: exact preview capture bridge not found")

method = r'''    @JavascriptInterface public void captureElementJpg(double left,double top,double width,double height,String filename,String requestId){
      activity.runOnUiThread(()->{
        WebView target=null;
        android.view.ViewGroup.LayoutParams oldParams=null;
        int oldWidth=0,oldHeight=0,oldScrollX=0,oldScrollY=0;
        android.graphics.Bitmap crop=null;
        try{
          MainActivity host=(MainActivity)activity;
          target=host.web;
          if(target==null||target.getWidth()<=0||target.getHeight()<=0)throw new Exception("صفحه پیش‌نمایش آماده عکس‌برداری نیست");
          oldParams=target.getLayoutParams();
          oldWidth=target.getWidth(); oldHeight=target.getHeight();
          oldScrollX=target.getScrollX(); oldScrollY=target.getScrollY();
          float scale=target.getScale();
          int x=(int)Math.floor(left*scale), y=(int)Math.floor(top*scale);
          int w=(int)Math.ceil(width*scale), h=(int)Math.ceil(height*scale);
          int fullHeight=(int)Math.ceil(target.getContentHeight()*scale);
          if(w<=0||h<=0||fullHeight<=0)throw new Exception("ابعاد صفحه پیش‌نمایش معتبر نیست");
          if(fullHeight>30000 || (long)w*h>40000000L)throw new Exception("ابعاد عکس پیش‌نمایش بیش از ظرفیت امن گوشی است");
          if(x<0||y<0||x+w>oldWidth+2||y+h>fullHeight+2)
            throw new Exception("مختصات پیش‌نمایش خارج از صفحه کامل است: "+x+","+y+","+w+","+h+"؛ ارتفاع کامل "+fullHeight);
          int expandedHeight=Math.max(oldHeight,fullHeight);
          android.view.ViewGroup.LayoutParams expanded=new android.view.ViewGroup.LayoutParams(oldParams==null?oldWidth:oldParams.width,expandedHeight);
          target.setLayoutParams(expanded);
          target.measure(android.view.View.MeasureSpec.makeMeasureSpec(oldWidth,android.view.View.MeasureSpec.EXACTLY),
                         android.view.View.MeasureSpec.makeMeasureSpec(expandedHeight,android.view.View.MeasureSpec.EXACTLY));
          target.layout(0,0,oldWidth,expandedHeight);
          target.scrollTo(0,0);
          target.invalidate();
          crop=android.graphics.Bitmap.createBitmap(w,h,android.graphics.Bitmap.Config.ARGB_8888);
          android.graphics.Canvas canvas=new android.graphics.Canvas(crop);
          canvas.drawColor(android.graphics.Color.WHITE);
          canvas.translate(-x,-y);
          target.draw(canvas);
          java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
          if(!crop.compress(android.graphics.Bitmap.CompressFormat.JPEG,96,out))throw new Exception("تبدیل تصویر پیش‌نمایش به JPG ناموفق بود");
          String encoded=android.util.Base64.encodeToString(out.toByteArray(),android.util.Base64.NO_WRAP);
          saveJpgInternal(encoded,filename,requestId);
        }catch(Exception e){
          android.util.Log.e("MinePrint","FIX514 full-page preview capture failed",e);
          notifyJpgSaveResult(requestId,false,"ذخیره تصویر کامل پیش‌نمایش ناموفق بود: "+(e.getMessage()==null?"خطای نامشخص":e.getMessage()));
        }finally{
          if(target!=null&&oldParams!=null){
            try{
              target.setLayoutParams(oldParams);
              target.measure(android.view.View.MeasureSpec.makeMeasureSpec(oldWidth,android.view.View.MeasureSpec.EXACTLY),
                             android.view.View.MeasureSpec.makeMeasureSpec(oldHeight,android.view.View.MeasureSpec.EXACTLY));
              target.layout(0,0,oldWidth,oldHeight);
              target.scrollTo(oldScrollX,oldScrollY);
              target.invalidate();
            }catch(Exception restoreError){android.util.Log.e("MinePrint","FIX514 WebView restore failed",restoreError);}
          }
          if(crop!=null&&!crop.isRecycled())crop.recycle();
        }
      });
    }
'''
s=s[:start]+method+s[end:]
if "WebView.enableSlowWholeDocumentDraw();" not in s:
    anchor="    web=new WebView(this);"
    if anchor not in s: raise SystemExit("FIX514: WebView initialization anchor missing")
    s=s.replace(anchor,"    WebView.enableSlowWholeDocumentDraw();\n"+anchor,1)
java.write_text(s,encoding="utf-8")

# Use document-relative coordinates: getBoundingClientRect() is viewport-relative.
for p in [root/"patches.js",root/"WEB_VERSION/patches.js",root/"app/src/main/assets/www/patches.js"]:
    if not p.is_file(): raise SystemExit(f"FIX514: runtime mirror missing: {p}")
    t=p.read_text(encoding="utf-8")
    old="window.MinePrint.captureElementJpg(rect.left,rect.top,rect.width,rect.height,filename,requestId);"
    new="window.MinePrint.captureElementJpg(rect.left+window.scrollX,rect.top+window.scrollY,rect.width,rect.height,filename,requestId);"
    if old not in t:
        if new not in t: raise SystemExit(f"FIX514: driver preview capture call not found in {p}")
    else:
        t=t.replace(old,new,1)
    p.write_text(t,encoding="utf-8")

# Keep the synchronized runtime cache versions aligned.
for p in [root/"persist.js",root/"WEB_VERSION/persist.js",root/"app/src/main/assets/www/persist.js"]:
    if p.is_file():
        t=p.read_text(encoding="utf-8")
        t=t.replace("patches.js?v=512","patches.js?v=514")
        p.write_text(t,encoding="utf-8")

print("FIX514: capture the full-height actual WebView preview by temporarily expanding the WebView, drawing the same DOM, cropping exact document coordinates, and restoring the original layout.")
